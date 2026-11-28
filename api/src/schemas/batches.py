import uuid
from datetime import datetime, timezone

from pydantic import (
    BaseModel, ConfigDict, computed_field, model_validator
)


class BatchIn(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    description: str
    start_date: datetime
    end_date: datetime

    @model_validator(mode="after")
    def validate_date_range(self):
        if self.end_date <= self.start_date:
            raise ValueError("end_date must be after start_date")
        return self


class BatchOut(BatchIn):
    uid: uuid.UUID
    manually_open: bool

    @computed_field
    @property
    def open(self) -> bool:
        now = datetime.now(timezone.utc)
        return (
            self.manually_open
            or self.start_date <= now <= self.end_date
        )


class BatchUpdateIn(BatchIn):
    manually_open: bool
