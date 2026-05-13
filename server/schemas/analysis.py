from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import date, datetime


class WeightRecordCreate(BaseModel):
    weight: float = Field(..., gt=0)
    record_date: date


class WeightRecordResponse(BaseModel):
    id: int
    weight: float
    record_date: date
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class WeightTrendResponse(BaseModel):
    records: list[WeightRecordResponse]
    min_weight: float
    max_weight: float
    avg_weight: float
    total_change: float


class WeeklyReportResponse(BaseModel):
    week_start: date
    week_end: date
    avg_calories_in: float
    avg_calories_out: float
    avg_net_calories: float
    avg_protein: float
    avg_fat: float
    avg_carbs: float
    total_exercise_minutes: int
    avg_weight: Optional[float] = None
    weight_change: Optional[float] = None
    daily_items: list[dict]


class MonthlyReportResponse(BaseModel):
    month_start: date
    month_end: date
    avg_calories_in: float
    avg_calories_out: float
    avg_net_calories: float
    avg_protein: float
    avg_fat: float
    avg_carbs: float
    total_exercise_minutes: int
    avg_weight: Optional[float] = None
    weight_change: Optional[float] = None
    goal_days: int = 0
    total_days: int = 0
