import datetime as dt
from typing import Literal

from pydantic import BaseModel, Field


class RecordCreate(BaseModel):
    """Request body for POST /records (no id)."""

    title: str = Field(min_length=3, max_length=100)
    amount: float = Field(gt=0)
    type: Literal["income", "expense"]
    date: dt.date
    category: str = Field(min_length=1, max_length=50)


class RecordResponse(RecordCreate):
    """Response model (includes the database-generated id)."""

    id: int


class MessageResponse(BaseModel):
    detail: str
