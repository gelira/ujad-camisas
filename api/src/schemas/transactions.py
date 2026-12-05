import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .shirts import ShirtShortOut


PaymentSource = Literal["pix", "money", "paid-pix"]

TransactionStatus = Literal["pending", "success", "canceled"]


class TransactionIn(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    shirt_id: uuid.UUID
    source: PaymentSource
    value_in_cents: int = Field(ge=100)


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