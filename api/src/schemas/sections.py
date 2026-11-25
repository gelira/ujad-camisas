import uuid
from pydantic import AliasPath, BaseModel, ConfigDict, Field


class SectionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uid: uuid.UUID
    name: str
    field_name: str = Field(
        validation_alias=AliasPath("field", "name")
    )