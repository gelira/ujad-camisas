import uuid

from sqlalchemy import select
from sqlalchemy.orm import contains_eager, joinedload

from src.database import DbSession
from src.models import Field, Section, UserSection
3

def _query_section(
        *,
        uid: uuid.UUID | None = None,
        user_id: int | None = None,
        join_field = False
):
    statement = select(Section).order_by(Section.name)

    if uid is not None:
        statement = statement.where(Section.uid == uid)

    if user_id is not None:
        statement = statement.join(UserSection).where(
            UserSection.user_id == user_id
        )

    if join_field:
        statement = (
            statement
            .join(Section.field)
            .options(contains_eager(Section.field).load_only(Field.name))
            .order_by(None)
            .order_by(Field.name, Section.name)
        )   

    return statement


async def get_sections_by_user_id(
        *,
        session: DbSession,
        user_id: int | None = None
) -> list[Section]:
    statement = _query_section(user_id=user_id, join_field=True)

    result = await session.execute(statement)

    return result.scalars().all()


async def get_section_and_users_by_uid(
    *,
    session: DbSession,
    uid: uuid.UUID,
    user_id: int | None = None,
) -> Section | None:
    statement = (
        _query_section(uid=uid, user_id=user_id, join_field=True)
        .options(
            joinedload(Section.user_sections).joinedload(UserSection.user)
        )
    )

    result = await session.execute(statement)

    return result.unique().scalar_one_or_none()


async def get_section_by_uid(
    *,
    session: DbSession,
    uid: uuid.UUID,
    user_id: int | None = None,
) -> Section | None:
    statement = _query_section(uid=uid, user_id=user_id)

    result = await session.execute(statement)

    return result.scalar_one_or_none()