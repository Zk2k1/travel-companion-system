from datetime import date, datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class AiDemandParseRequest(BaseModel):
    raw_text: str = Field(min_length=4, max_length=1000, description="用户自然语言旅行需求描述")


class PartnerMatchRequest(BaseModel):
    plan_id: int
    top_k: int = Field(default=8, ge=1, le=30)
    same_destination_only: bool = False


class TeamOptimizeRequest(BaseModel):
    plan_id: int
    team_size: int = Field(default=4, ge=2, le=10)
    min_overlap_days: int = Field(default=2, ge=1, le=15)
    min_credit_score: float = Field(default=70.0, ge=0.0, le=100.0)
    alpha_fairness: float = Field(default=0.65, ge=0.0, le=1.0)


class TeamCreateRequest(BaseModel):
    plan_id: Optional[int] = None
    name: str = Field(min_length=2, max_length=128)
    destination_name: str = Field(min_length=1, max_length=64)
    start_date: date
    end_date: date
    budget_per_person: int = Field(default=3000, ge=0)
    max_members: int = Field(default=4, ge=2, le=20)
    compatibility_score: Optional[float] = None
    description: Optional[str] = None
    invite_user_ids: List[int] = Field(default_factory=list)


class TeamApplicationCreate(BaseModel):
    type: str = Field(default="apply", pattern="^(apply|invite)$")
    target_user_id: Optional[int] = None
    message: Optional[str] = Field(default=None, max_length=255)


class TeamApplicationReview(BaseModel):
    status: str = Field(pattern="^(approved|rejected|cancelled)$")


class TeamMemberBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    role: str
    join_status: str
    joined_at: datetime
    nickname: Optional[str] = None
    city: Optional[str] = None
    credit_score: Optional[float] = None


class TeamApplicationOut(BaseModel):
    id: int
    team_id: int
    user_id: int
    nickname: str
    credit_score: float
    type: str
    message: Optional[str] = None
    status: str
    created_at: datetime
    reviewed_at: Optional[datetime] = None
