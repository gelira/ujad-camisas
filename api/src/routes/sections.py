import uuid

from fastapi import APIRouter, HTTPException, status

from src.authorization import AuthenticatedUser
from src.database import DbSession
from src.schemas.sections import SectionOut, SectionDetailsOut
from src.services.sections import (
    get_sections_by_user_id, get_section_and_users_by_uid
)


router = APIRouter(tags=["Sections"])


@router.get("/sections", response_model=list[SectionOut])
async def list_sections(
    session: DbSession,
    user: AuthenticatedUser,
    user_id: int | None = None
):
    if not user.admin:
        user_id = user.id

    return await get_sections_by_user_id(session=session, user_id=user_id)


@router.get("/sections/{section_id}", response_model=SectionDetailsOut)
async def retrive_section(
    session: DbSession,
    user: AuthenticatedUser,
    section_id: uuid.UUID
):
    user_id = None if user.admin else user.id

    section = await get_section_and_users_by_uid(
        session=session,
        user_id=user_id,
        uid=section_id
    )

    if section is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Section not found"
        )

    return section
