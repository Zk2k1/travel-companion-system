from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


class UserRegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=64)
    email: str = Field(min_length=5, max_length=128)
    password: str = Field(min_length=6, max_length=64)
    nickname: str = Field(min_length=1, max_length=64)
    city: Optional[str] = Field(default=None, max_length=64)


class UserLoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=128, description="用户名或邮箱")
    password: str = Field(min_length=1, max_length=64)


class UserProfileUpdate(BaseModel):
    nickname: Optional[str] = Field(default=None, min_length=1, max_length=64)
    avatar_url: Optional[str] = Field(default=None, max_length=255)
    gender: Optional[str] = Field(default=None, pattern="^(male|female|unknown)$")
    age: Optional[int] = Field(default=None, ge=16, le=90)
    city: Optional[str] = Field(default=None, max_length=64)
    bio: Optional[str] = Field(default=None, max_length=500)


class UserAdminUpdate(BaseModel):
    role: Optional[str] = Field(default=None, pattern="^(user|admin)$")
    status: Optional[str] = Field(default=None, pattern="^(active|banned)$")


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    nickname: str
    avatar_url: Optional[str] = None
    gender: str
    age: Optional[int] = None
    city: Optional[str] = None
    bio: Optional[str] = None
    role: str
    status: str
    credit_score: float
    created_at: datetime


class PreferenceUpsert(BaseModel):
    interest_tags: List[str] = Field(default_factory=list)
    budget_min: int = Field(default=1000, ge=0, le=200000)
    budget_max: int = Field(default=5000, ge=0, le=500000)
    travel_pace: str = Field(default="moderate", pattern="^(relaxed|moderate|intensive)$")
    accommodation_pref: str = Field(default="comfort", pattern="^(hostel|budget|comfort|luxury)$")
    transport_pref: str = Field(default="public", pattern="^(public|self_drive|charter|mixed)$")
    diet_pref: Optional[str] = Field(default=None, max_length=64)
    wake_up_habit: str = Field(default="normal", pattern="^(early_bird|normal|night_owl)$")
    smoking_ok: bool = False
    personality_tags: List[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def check_budget_range(self):
        if self.budget_max < self.budget_min:
            raise ValueError("预算上限不能小于预算下限")
        return self


class PreferenceOut(PreferenceUpsert):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    updated_at: datetime


class VacationCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    start_date: date
    end_date: date
    flexibility_days: int = Field(default=0, ge=0, le=15)
    constraint_note: Optional[str] = Field(default=None, max_length=255)
    status: str = Field(default="available", pattern="^(available|booked|expired)$")

    @model_validator(mode="after")
    def check_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("结束日期不能早于开始日期")
        return self


class VacationUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=100)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    flexibility_days: Optional[int] = Field(default=None, ge=0, le=15)
    constraint_note: Optional[str] = Field(default=None, max_length=255)
    status: Optional[str] = Field(default=None, pattern="^(available|booked|expired)$")


class VacationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    title: str
    start_date: date
    end_date: date
    flexibility_days: int
    constraint_note: Optional[str] = None
    status: str
    created_at: datetime
