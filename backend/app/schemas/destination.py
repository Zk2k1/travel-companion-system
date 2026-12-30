from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class AttractionCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    category: Optional[str] = Field(default=None, max_length=32)
    ticket_price: float = Field(default=0.0, ge=0)
    suggested_hours: float = Field(default=2.0, gt=0, le=24)
    open_time: Optional[str] = Field(default=None, max_length=64)
    address: Optional[str] = Field(default=None, max_length=255)
    transport_info: Optional[str] = Field(default=None, max_length=255)
    tags: List[str] = Field(default_factory=list)


class AttractionOut(AttractionCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    destination_id: int
    created_at: datetime


class DestinationCreate(BaseModel):
    name: str = Field(min_length=1, max_length=64)
    province: Optional[str] = Field(default=None, max_length=64)
    country: str = Field(default="中国", max_length=64)
    category: str = Field(default="leisure", pattern="^(nature|culture|city|island|leisure)$")
    avg_daily_budget: int = Field(default=500, ge=0)
    best_seasons: List[str] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list)
    description: Optional[str] = None
    cover_url: Optional[str] = Field(default=None, max_length=255)
    is_hot: bool = False


class DestinationOut(DestinationCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class DestinationDetailOut(DestinationOut):
    attractions: List[AttractionOut] = Field(default_factory=list)
