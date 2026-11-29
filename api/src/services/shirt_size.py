import uuid

from fastapi import HTTPException, status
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


async def get_shirt_size_by_uid_or_404(
        *,
        session: DbSession,
        uid: uuid.UUID
):
    result = await get_shirt_size_by_uid(session=session, uid=uid)

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shirt size not found"
        )

    return result
