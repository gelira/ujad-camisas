import uuid

from fastapi import APIRouter, HTTPException, status

from src.authorization import AuthenticatedUser
from src.database import DbSession
from src.models import Shirt
from src.schemas.shirts import ShirtIn, ShirtOut
from src.services.batches import get_batch_by_uid
from src.services.sections import get_section_by_uid
from src.services.shirt_design import get_shirt_design_by_uid
from src.services.shirt_size import get_shirt_size_by_uid
from src.services.shirts import get_shirts_by_batch_id_and_section_id


router = APIRouter(tags=["Shirts"])


@router.get("/shirts", response_model=list[ShirtOut])
async def create_shirt(
    session: DbSession,
    user: AuthenticatedUser,
    batch_id: uuid.UUID,
    section_id: uuid.UUID
):
    batch = await get_batch_by_uid(session=session, uid=batch_id)

    if batch is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Batch not found or not opened"
        )

    section = await get_section_by_uid(
        session=session,
        uid=section_id,
        user_id=None if user.admin else user.id
    )

    if section is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Section not found or you don't access to it"
        )

    return await get_shirts_by_batch_id_and_section_id(
        session=session,
        batch_id=batch.id,
        section_id=section.id
    )


@router.post(
        "/shirts",
        response_model=ShirtOut,
        status_code=status.HTTP_201_CREATED
)
async def create_shirt(
    session: DbSession,
    user: AuthenticatedUser,
    body: ShirtIn
):
    batch = await get_batch_by_uid(
        session=session,
        uid=body.batch_id,
        open=True
    )

    if batch is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Batch not found or not opened"
        )

    section = await get_section_by_uid(
        session=session,
        uid=body.section_id,
        user_id=None if user.admin else user.id
    )

    if section is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Section not found or you don't access to it"
        )

    shirt_size = await get_shirt_size_by_uid(
        session=session,
        uid=body.shirt_size_id
    )

    if shirt_size is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shirt size not found"
        )

    shirt_design = await get_shirt_design_by_uid(
        session=session,
        uid=body.shirt_design_id
    )

    if shirt_design is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shirt design not found"
        )

    shirt = Shirt(
        batch=batch,
        section=section,
        shirt_design=shirt_design,
        shirt_size=shirt_size,
        shirt_design_description=shirt_design.description,
        shirt_size_description=shirt_size.description,
        value_in_cents=shirt_design.value_in_cents,
        person_name=body.person_name,
    )

    session.add(shirt)
    await session.flush()

    return shirt
    

