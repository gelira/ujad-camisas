import uuid

from fastapi import APIRouter, HTTPException, status

from src.authorization import AuthenticatedUser
from src.database import DbSession
from src.models import Transaction
from src.schemas.transactions import TransactionIn, TransactionOut, TransactionStatus
from src.services.shirts import get_shirt_by_uid_or_404, update_paid_amound
from src.services.transactions import get_transaction_by_uid_or_404


router = APIRouter(tags=["Transactions"])


@router.post(
        "/transactions",
        response_model=TransactionOut,
        status_code=status.HTTP_201_CREATED
)
async def create_transaction(
    session: DbSession,
    user: AuthenticatedUser,
    body: TransactionIn
):
    shirt = await get_shirt_by_uid_or_404(
        session=session,
        uid=body.shirt_id,
        user_id=None if user.admin else user.id
    )

    remaining_amount = shirt.value_in_cents - shirt.paid_amount_in_cents

    if remaining_amount < body.value_in_cents:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Value exceed remaining to be paid"
        )

    tstatus: TransactionStatus = "pending" if body.source == "pix" else "success"

    transaction = Transaction(
        **body.model_dump(exclude={"shirt_id"}),
        shirt=shirt,
        status=tstatus
    )

    session.add(transaction)
    await session.flush()

    if tstatus == "success":
        await update_paid_amound(
            session=session,
            shirt_id=shirt.id,
            value_in_cents=body.value_in_cents
        )

    return transaction


@router.get(
        "/transactions/{uid}",
        response_model=TransactionOut,
)
async def retrive_transaction(
    session: DbSession,
    uid: uuid.UUID
):
    return await get_transaction_by_uid_or_404(
        session=session,
        user_id=None,
        uid=uid
    )


@router.delete(
        "/transactions/{uid}",
        response_model=TransactionOut,
)
async def cancel_transaction(
    session: DbSession,
    user: AuthenticatedUser,
    uid: uuid.UUID
):
    transaction = await get_transaction_by_uid_or_404(
        session=session,
        uid=uid,
        user_id=None if user.admin else user.id
    )

    if transaction.status == "success":
        await update_paid_amound(
            session=session,
            shirt_id=transaction.shirt_id,
            value_in_cents=-transaction.value_in_cents
        )

    transaction.status = "canceled"

    return transaction
