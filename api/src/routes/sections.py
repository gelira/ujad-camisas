import uuid

from fastapi import APIRouter, HTTPException, Response, status
from sqlalchemy import delete

from src.authorization import AuthenticatedUser, AdminUserDependency
from src.database import DbSession
from src.models import UserSection
from src.schemas.sections import SectionOut, SectionDetailsOut, SectionUsersIn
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


@router.post(
        "/sections/{section_id}/users",
        dependencies=[AdminUserDependency],
        response_model=None
)
async def set_section_users(
    session: DbSession,
    section_id: uuid.UUID,
    body: SectionUsersIn
):
    section = await get_section_and_users_by_uid(
        session=session,
        uid=section_id
    )

    if section is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Section not found"
        )

    current_user_ids = list(map(lambda u: u.id, section.users))

    try:
        for user_id in body.user_ids:
            if user_id not in current_user_ids:
                session.add(UserSection(section_id=section.id, user_id=user_id))

        await session.flush()

        return Response()

    except:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST)


@router.delete(
        "/sections/{section_id}/users/{user_id}",
        dependencies=[AdminUserDependency],
        response_model=None
)
async def delete_section_user(
    session: DbSession,
    section_id: uuid.UUID,
    user_id: int
):
    section = await get_section_and_users_by_uid(
        session=session,
        uid=section_id
    )

    if section is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Section not found"
        )

    statement = delete(UserSection).where(
        UserSection.section_id == section.id,
        UserSection.user_id == user_id
    )

    await session.execute(statement)
    await session.flush()

    return Response()
