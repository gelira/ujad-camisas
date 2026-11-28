import uuid

from sqlalchemy import select
from sqlalchemy.orm import contains_eager, joinedload

from src.database import DbSession
from src.models import Batch


async def get_batches(
        *,
        session: DbSession,
) -> list[Batch]:
    statement = select(Batch).order_by(Batch.description.desc())

    result = await session.execute(statement)

    return result.scalars().all()
