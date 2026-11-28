import uuid

from sqlalchemy import select

from src.database import DbSession
from src.models import ShirtDesign


async def get_shirt_designs(
        *,
        session: DbSession,
) -> list[ShirtDesign]:
    statement = select(ShirtDesign).order_by(ShirtDesign.description)
    result = await session.execute(statement)

    return result.scalars().all()


async def get_shirt_design_by_uid(
        *,
        session: DbSession,
        uid: uuid.UUID
):
    statement = select(ShirtDesign).where(ShirtDesign.uid == uid)
    result = await session.execute(statement)

    return result.scalar_one_or_none()