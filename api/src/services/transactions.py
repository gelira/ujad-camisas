import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from src.database import DbSession
from src.models import Section, Shirt, UserSection, Transaction


async def get_transaction_by_uid_or_404(
        *,
        session: DbSession,
        uid: uuid.UUID,
        user_id: int | None = None
):
    statement = (
        select(Transaction)
        .where(Transaction.uid == uid)
        .options(joinedload(Transaction.shirt))
    )

    if user_id is not None:
        statement = (
            statement
            .join(Shirt)
            .join(Section)
            .join(UserSection)
            .where(UserSection.user_id == user_id)
        )

    result = await session.execute(statement)

    transaction = result.scalar_one_or_none()

    if transaction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )

    return transaction
