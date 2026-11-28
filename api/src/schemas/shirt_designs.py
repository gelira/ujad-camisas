import uuid

from pydantic import BaseModel, ConfigDict


class ShirtDesignOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uid: uuid.UUID
    description: str
    value_in_cents: int
