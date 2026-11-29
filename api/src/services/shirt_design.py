import uuid

from fastapi import HTTPException, status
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


async def get_shirt_design_by_uid_or_404(
        *,
        session: DbSession,
        uid: uuid.UUID
):
    result = await get_shirt_design_by_uid(session=session, uid=uid)

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shirt design not found"
        )

    return result
