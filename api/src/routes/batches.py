import uuid

from fastapi import APIRouter, HTTPException, status

from src.authorization import AuthenticatedUserDependency, AdminUserDependency
from src.database import DbSession
from src.models import Batch
from src.schemas.batches import BatchIn, BatchOut, BatchUpdateIn
from src.services.batches import get_batch_by_uid, get_batches


router = APIRouter(tags=["Batches"])


@router.get(
        "/batches",
        dependencies=[AuthenticatedUserDependency],
        response_model=list[BatchOut]
)
async def list_batches(session: DbSession):
    return await get_batches(session=session)


@router.post(
        "/batches",
        dependencies=[AdminUserDependency],
        response_model=BatchOut,
        status_code=status.HTTP_201_CREATED
)
async def create_batch(session: DbSession, body: BatchIn):
    batch = Batch(**body.model_dump())

    session.add(batch)

    await session.flush()

    return batch


@router.put(
        "/batches/{uid}",
        dependencies=[AdminUserDependency],
        response_model=BatchOut
)
async def update_batch(session: DbSession, uid: uuid.UUID, body: BatchUpdateIn):
    batch = await get_batch_by_uid(session=session, uid=uid)

    if batch is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Batch not found",
        )

    batch.description = body.description
    batch.manually_open = body.manually_open
    batch.start_date = body.start_date
    batch.end_date = body.end_date

    await session.flush()

    return batch
