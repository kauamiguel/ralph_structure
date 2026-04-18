"""Pydantic request/response models."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: int
    email: str

    model_config = ConfigDict(from_attributes=True)


class LabelCreate(BaseModel):
    name: str = Field(min_length=1, max_length=128)
    color: Optional[str] = Field(None, max_length=32)


class LabelUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=128)
    color: Optional[str] = None


class LabelResponse(BaseModel):
    id: int
    name: str
    color: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class ExpenseCreate(BaseModel):
    amount_minor: int = Field(gt=0)
    currency: str = Field(min_length=3, max_length=3, pattern=r"^[A-Z]{3}$")
    occurred_at: datetime
    title: str = Field(min_length=1, max_length=255)
    notes: Optional[str] = None
    label_id: Optional[int] = None


class ExpenseUpdate(BaseModel):
    amount_minor: Optional[int] = Field(None, gt=0)
    currency: Optional[str] = Field(None, min_length=3, max_length=3, pattern=r"^[A-Z]{3}$")
    occurred_at: Optional[datetime] = None
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    notes: Optional[str] = None
    label_id: Optional[int] = None


class ExpenseResponse(BaseModel):
    id: int
    user_id: int
    label_id: Optional[int] = None
    amount_minor: int
    currency: str
    occurred_at: datetime
    title: str
    notes: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ReportByLabelRow(BaseModel):
    label_id: Optional[int] = None
    label_name: Optional[str] = None
    color: Optional[str] = None
    currency: str
    total_minor: int
    percent_of_period: float
