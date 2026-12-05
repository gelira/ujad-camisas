import uuid

from fastapi import HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.orm import joinedload

from src.database import DbSession
from src.models import Batch, Section, Shirt, UserSection


def _query_shirt(joined_loads = True):
    statement = select(Shirt).order_by(Shirt.person_name)

    if joined_loads:
        statement = statement.options(
            joinedload(Shirt.section),
            joinedload(Shirt.batch),
            joinedload(Shirt.shirt_design),
            joinedload(Shirt.shirt_size),
        )

    return statement


async def get_shirts_by_batch_id_and_section_id(
        *,
        session: DbSession,
        batch_id: uuid.UUID,
        section_id: uuid.UUID,
        user_id: int | None = None
) -> list[Shirt]:
    statement = (
        _query_shirt()
        .join(Batch)
        .join(Section)
        .where(Batch.uid == batch_id, Section.uid == section_id)
    )

    if user_id is not None:
        statement = (
            statement
            .join(UserSection)
            .where(UserSection.user_id == user_id)
        )

    result = await session.execute(statement)

    return result.scalars().all()


async def get_shirt_by_uid(
        *,
        session: DbSession,
        uid: uuid.UUID,
        user_id: int | None = None,
        joined_loads = True
):
    statement = _query_shirt(joined_loads).where(Shirt.uid == uid)

    if user_id is not None:
        statement = (
            statement
            .join(Section)
            .join(UserSection)
            .where(UserSection.user_id == user_id)
        )

    result = await session.execute(statement)

    return result.scalar_one_or_none()

async def get_shirt_by_uid_or_404(
        *,
        session: DbSession,
        uid: uuid.UUID,
        user_id: int | None = None,
        joined_loads = False
):
    result = await get_shirt_by_uid(
        session=session,
        uid=uid,
        user_id=user_id,
        joined_loads=joined_loads
    )

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shirt not found"
        )

    return result


async def update_paid_amound(
        *,
        session: DbSession,
        shirt_id: int,
        value_in_cents: int
):
    await session.execute(
        update(Shirt)
        .where(Shirt.id == shirt_id)
        .values(paid_amount_in_cents=Shirt.paid_amount_in_cents + value_in_cents)
    )
