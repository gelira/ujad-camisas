import uuid

from pydantic import BaseModel, ConfigDict


class ShirtSizeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uid: uuid.UUID
    description: str
