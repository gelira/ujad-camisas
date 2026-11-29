from sqlalchemy import select
from sqlalchemy.orm import joinedload

from src.database import DbSession
from src.models import Shirt


async def get_shirts_by_batch_id_and_section_id(
        *,
        session: DbSession,
        batch_id: int,
        section_id: int 
) -> list[Shirt]:
    statement = select(Shirt).where(
        Shirt.batch_id == batch_id,
        Shirt.section_id == section_id
    ).options(
        joinedload(Shirt.section),
        joinedload(Shirt.batch),
        joinedload(Shirt.shirt_design),
        joinedload(Shirt.shirt_size),
    ).order_by(Shirt.person_name)

    result = await session.execute(statement)

    return result.scalars().all()
