
import uuid
from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class GenerateAuthCodeIn(BaseModel):
    email: EmailStr


class GenerateAuthCodeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uid: uuid.UUID
    expired_at: datetime


class VerifyAuthCodeIn(BaseModel):
    uid: uuid.UUID
    code: str = Field(pattern=r"^\d{6}$", description="Authentication code consisting of 6 digits")


class VerifyAuthCodeOut(BaseModel):
    token: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str


class UserInfoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    email: str