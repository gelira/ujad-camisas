import uuid

from sqlalchemy import select

from src.database import DbSession
from src.models import Batch


async def get_batches(
        *,
        session: DbSession,
) -> list[Batch]:
    statement = select(Batch).order_by(Batch.description.desc())

    result = await session.execute(statement)

    return result.scalars().all()


async def get_batch_by_uid(
        *,
        session: DbSession,
        uid: uuid.UUID,
) -> Batch | None:
    statement = select(Batch).where(Batch.uid == uid)

    result = await session.execute(statement)

    return result.scalar_one_or_none()
