from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import date, datetime


class ExerciseResponse(BaseModel):
    id: int
    name: str
    category: str
    met: float
    unit: str

    model_config = ConfigDict(from_attributes=True)


class ExerciseSearchResult(BaseModel):
    items: list[ExerciseResponse]
    total: int


class ExerciseRecordCreate(BaseModel):
    exercise_id: Optional[int] = None
    exercise_name: str = Field(..., min_length=1, max_length=64)
    duration: int = Field(..., gt=0)
    met: float = Field(..., gt=0)
    calories: float = Field(..., gt=0)
    record_date: date


class ExerciseRecordResponse(BaseModel):
    id: int
    exercise_name: str
    exercise_id: Optional[int] = None
    duration: int
    met: float
    calories: float
    record_date: date
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ExerciseRecordListResponse(BaseModel):
    items: list[ExerciseRecordResponse]
    total_calories: float
    total_duration: int
    total_count: int
