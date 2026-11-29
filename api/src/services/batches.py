import uuid
from datetime import datetime, timezone

from sqlalchemy import and_, or_, select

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
        open: bool | None = None
) -> Batch | None:
    statement = select(Batch).where(Batch.uid == uid)

    if open:
        now = datetime.now(timezone.utc)
        statement = statement.where(
            or_(
                Batch.manually_open.is_(True),
                and_(
                    Batch.start_date <= now,
                    now <= Batch.end_date,
                ),
            )
        )

    result = await session.execute(statement)

    return result.scalar_one_or_none()


def check_open_batch(batch: Batch) -> bool:
    now = datetime.now(timezone.utc)

    return batch.manually_open or (
        batch.start_date <= now <= batch.end_date
    )
