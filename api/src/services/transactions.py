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


async def get_transactions_by_shirt_id_or_section_id(
        *,
        session: DbSession,
        shirt_id: uuid.UUID | None = None,
        section_id: uuid.UUID | None = None,
        user_id: int | None = None
):
    statement = (
        select(Transaction)
        .options(joinedload(Transaction.shirt))
        .join(Shirt)
        .join(Section)
        .order_by(Transaction.created_at.desc())
    )

    if user_id is not None:
        statement = (
            statement
            .join(UserSection)
            .where(UserSection.user_id == user_id)
        )

    if shirt_id is not None:
        statement = statement.where(Shirt.uid == shirt_id)

    elif section_id is not None:
        statement = statement.where(Section.uid == section_id)

    result = await session.execute(statement)

    return result.scalars().all()
