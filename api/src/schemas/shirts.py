import uuid

from pydantic import AliasPath, BaseModel, ConfigDict, Field


class ShirtIn(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    batch_id: uuid.UUID
    section_id: uuid.UUID
    shirt_design_id: uuid.UUID
    shirt_size_id: uuid.UUID
    person_name: str


class ShirtShortOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uid: uuid.UUID
    person_name: str
    shirt_design_description: str
    shirt_size_description: str
    value_in_cents: int
    paid_amount_in_cents: int


class ShirtOut(ShirtShortOut):
    batch_id: uuid.UUID = Field(validation_alias=AliasPath("batch", "uid"))
    section_id: uuid.UUID = Field(validation_alias=AliasPath("section", "uid"))
    shirt_design_id: uuid.UUID = Field(validation_alias=AliasPath("shirt_design", "uid"))
    shirt_size_id: uuid.UUID = Field(validation_alias=AliasPath("shirt_size", "uid"))


class ShirtUpdateIn(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    shirt_design_id: uuid.UUID
    shirt_size_id: uuid.UUID
    person_name: str
