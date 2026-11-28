import uuid

from sqlalchemy import select

from src.database import DbSession
from src.models import ShirtSize


async def get_shirt_sizes(
        *,
        session: DbSession,
) -> list[ShirtSize]:
    statement = select(ShirtSize).order_by(ShirtSize.order_to_show)
    result = await session.execute(statement)

    return result.scalars().all()


async def get_shirt_size_by_uid(
        *,
        session: DbSession,
        uid: uuid.UUID
):
    statement = select(ShirtSize).where(ShirtSize.uid == uid)
    result = await session.execute(statement)

    return result.scalar_one_or_none()
