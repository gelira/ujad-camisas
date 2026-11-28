import uuid

from pydantic import AliasPath, BaseModel, ConfigDict, Field

from .auth import UserOut


class SectionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uid: uuid.UUID
    name: str
    field_name: str = Field(
        validation_alias=AliasPath("field", "name")
    )


class SectionDetailsOut(SectionOut):
    users: list[UserOut]


class SectionUsersIn(BaseModel):
    user_ids: list[int]
