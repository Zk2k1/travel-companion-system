from datetime import date, datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


class TravelPlanCreate(BaseModel):
    title: str = Field(min_length=2, max_length=128)
    destination_id: Optional[int] = None
    destination_name: str = Field(min_length=1, max_length=64)
    start_date: date
    end_date: date
    budget_min: int = Field(ge=0, le=500000)
    budget_max: int = Field(ge=0, le=500000)
    target_size: int = Field(default=4, ge=2, le=20)
    raw_prompt: Optional[str] = None
    parsed_constraints: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None

    @model_validator(mode="after")
    def validate_ranges(self):
        if self.end_date < self.start_date:
            raise ValueError("返程日期不能早于出发日期")
        if self.budget_max < self.budget_min:
            raise ValueError("预算上限不能小于预算下限")
        return self


class TravelPlanUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=128)
    destination_id: Optional[int] = None
    destination_name: Optional[str] = Field(default=None, min_length=1, max_length=64)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    budget_min: Optional[int] = Field(default=None, ge=0, le=500000)
    budget_max: Optional[int] = Field(default=None, ge=0, le=500000)
    target_size: Optional[int] = Field(default=None, ge=2, le=20)
    notes: Optional[str] = None
    status: Optional[str] = Field(default=None, pattern="^(draft|open|matched|completed|cancelled)$")


class TravelPlanAuthor(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    nickname: str
    city: Optional[str] = None
    credit_score: float


class TravelPlanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    title: str
    destination_id: Optional[int] = None
    destination_name: str
    start_date: date
    end_date: date
    budget_min: int
    budget_max: int
    target_size: int
    raw_prompt: Optional[str] = None
    parsed_constraints: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None
    status: str
    created_at: datetime
    updated_at: datetime
    author: Optional[TravelPlanAuthor] = None
