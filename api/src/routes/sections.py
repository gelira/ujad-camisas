from fastapi import APIRouter

from src.authorization import AuthenticatedUser
from src.database import DbSession
from src.schemas.sections import SectionOut
from src.services.sections import get_sections_by_user_id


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
