import uuid

from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import IntegrityError

from src.authorization import AuthenticatedUser
from src.database import DbSession
from src.models import Shirt
from src.schemas.shirts import ShirtIn, ShirtOut, ShirtUpdateIn
from src.services.batches import get_batch_by_uid, check_open_batch
from src.services.sections import get_section_by_uid
from src.services.shirt_design import get_shirt_design_by_uid_or_404
from src.services.shirt_size import get_shirt_size_by_uid_or_404
from src.services.shirts import (
    get_shirts_by_batch_id_and_section_id, get_shirt_by_uid
)


router = APIRouter(tags=["Shirts"])


@router.get("/shirts", response_model=list[ShirtOut])
async def list_shirts(
    session: DbSession,
    user: AuthenticatedUser,
    batch_id: uuid.UUID,
    section_id: uuid.UUID
):
    return await get_shirts_by_batch_id_and_section_id(
        session=session,
        batch_id=batch_id,
        section_id=section_id,
        user_id=None if user.admin else user.id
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

    shirt_size = await get_shirt_size_by_uid_or_404(
        session=session,
        uid=body.shirt_size_id
    )

    shirt_design = await get_shirt_design_by_uid_or_404(
        session=session,
        uid=body.shirt_design_id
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
    

@router.put("/shirts/{uid}", response_model=ShirtOut)
async def update_shirt(
    session: DbSession,
    user: AuthenticatedUser,
    uid: uuid.UUID,
    body: ShirtUpdateIn
):
    shirt = await get_shirt_by_uid(
        session=session,
        uid=uid,
        user_id=None if user.admin else user.id
    )

    if shirt is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Shirt not found or you don't access to it"
        )

    if not check_open_batch(shirt.batch):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Batch closed"
        )

    shirt_size = await get_shirt_size_by_uid_or_404(
        session=session,
        uid=body.shirt_size_id
    )

    shirt_design = await get_shirt_design_by_uid_or_404(
        session=session,
        uid=body.shirt_design_id
    )

    shirt.person_name = body.person_name
    shirt.shirt_design = shirt_design
    shirt.shirt_design_description = shirt_design.description
    shirt.shirt_size = shirt_size
    shirt.shirt_size_description = shirt_size.description
    shirt.value_in_cents = shirt_design.value_in_cents

    await session.flush()

    return shirt


@router.delete(
        "/shirts/{uid}",
        response_model=None,
        status_code=status.HTTP_204_NO_CONTENT
)
async def delete_shirt(
    session: DbSession,
    user: AuthenticatedUser,
    uid: uuid.UUID
):
    shirt = await get_shirt_by_uid(
        session=session,
        uid=uid,
        user_id=None if user.admin else user.id
    )

    if shirt is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Shirt not found or you don't access to it"
        )

    if not check_open_batch(shirt.batch):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Batch closed"
        )

    try:
        await session.delete(shirt)
        await session.flush()

    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You can not delete this shirt"
        )

    return shirt
