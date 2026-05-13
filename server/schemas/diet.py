from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import date, datetime


class DietRecordCreate(BaseModel):
    food_id: Optional[int] = None
    food_name: str = Field(..., min_length=1, max_length=64)
    amount: float = Field(..., gt=0)
    unit: str = "g"
    calories: float = Field(..., gt=0)
    protein: float = 0.0
    fat: float = 0.0
    carbs: float = 0.0
    meal_type: str = "lunch"
    record_date: date


class DietRecordUpdate(BaseModel):
    amount: Optional[float] = None
    unit: Optional[str] = None
    calories: Optional[float] = None
    protein: Optional[float] = None
    fat: Optional[float] = None
    carbs: Optional[float] = None
    meal_type: Optional[str] = None


class DietRecordResponse(BaseModel):
    id: int
    food_name: str
    food_id: Optional[int] = None
    amount: float
    unit: str
    calories: float
    protein: float
    fat: float
    carbs: float
    meal_type: str
    record_date: date
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DietRecordListResponse(BaseModel):
    items: list[DietRecordResponse]
    total_calories: float
    total_protein: float
    total_fat: float
    total_carbs: float
