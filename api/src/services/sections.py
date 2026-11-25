from sqlalchemy import select
from sqlalchemy.orm import contains_eager

from src.database import DbSession
from src.models import Field, Section, UserSection


async def get_sections_by_user_id(
        *,
        session: DbSession,
        user_id: int | None = None
) -> list[Section]:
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

    result = await session.execute(statement)

    return result.scalars().all()
