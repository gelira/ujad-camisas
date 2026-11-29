import uuid

from sqlalchemy import select
from sqlalchemy.orm import joinedload

from src.database import DbSession
from src.models import Batch, Section, Shirt, UserSection


def _query_shirt():
    return select(Shirt).options(
        joinedload(Shirt.section),
        joinedload(Shirt.batch),
        joinedload(Shirt.shirt_design),
        joinedload(Shirt.shirt_size),
    ).order_by(Shirt.person_name)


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
        user_id: int | None = None 
):
    statement = _query_shirt().where(Shirt.uid == uid)

    if user_id is not None:
        statement = (
            statement
            .join(Section)
            .join(UserSection)
            .where(UserSection.user_id == user_id)
        )

    result = await session.execute(statement)

    return result.scalar_one_or_none()