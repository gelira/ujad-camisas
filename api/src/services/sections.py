import uuid

from sqlalchemy import select
from sqlalchemy.orm import contains_eager, joinedload

from src.database import DbSession
from src.models import Field, Section, UserSection


def _query_section(
        *,
        user_id: int | None = None
):
    statement = (
        select(Section)
        .join(Section.field)
        .options(contains_eager(Section.field).load_only(Field.name))
        .order_by(Field.name, Section.name)
    )

    if user_id is not None:
        statement = statement.join(UserSection).where(
            UserSection.user_id == user_id
        )

    return statement


async def get_sections_by_user_id(
        *,
        session: DbSession,
        user_id: int | None = None
) -> list[Section]:
    statement = _query_section(user_id=user_id)

    result = await session.execute(statement)

    return result.scalars().all()


async def get_section_and_users_by_uid(
    *,
    session: DbSession,
    uid: uuid.UUID,
    user_id: int | None = None,
) -> Section | None:
    statement = (
        _query_section(user_id=user_id)
        .where(Section.uid == uid)
        .options(
            joinedload(Section.user_sections).joinedload(UserSection.user)
        )
    )

    result = await session.execute(statement)

    return result.unique().scalar_one_or_none()
