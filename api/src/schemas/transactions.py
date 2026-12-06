import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .shirts import ShirtShortOut


PaymentSource = Literal["pix", "money", "paid-pix"]

TransactionStatus = Literal["pending", "success", "canceled"]


class TransactionIn(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    shirt_id: uuid.UUID
    source: PaymentSource
    value_in_cents: int = Field(ge=100)


class TransactionWebhookIn(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uid: uuid.UUID


class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uid: uuid.UUID
    source: str
    status: str
    value_in_cents: int
    created_at: datetime
    updated_at: datetime
    expired_at: datetime | None
    shirt: ShirtShortOut


class TransactionQuery(BaseModel):
    section_id: uuid.UUID | None = None
    shirt_id: uuid.UUID | None = None

    @model_validator(mode="after")
    def check_at_least_one(self):
        if not self.section_id and not self.shirt_id:
            raise ValueError("You need to query by section_id or shirt_id")
        return self
