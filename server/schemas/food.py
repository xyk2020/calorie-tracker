from pydantic import BaseModel, Field, ConfigDict
from typing import Optional


class FoodResponse(BaseModel):
    id: int
    name: str
    category: str
    calories: float
    protein: float
    fat: float
    carbs: float
    unit: str

    model_config = ConfigDict(from_attributes=True)


class FoodSearchResult(BaseModel):
    items: list[FoodResponse]
    total: int


class CustomFoodCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=64)
    category: str = "其他"
    calories: float = Field(..., gt=0)
    protein: float = 0.0
    fat: float = 0.0
    carbs: float = 0.0
    unit: str = "g"


class CustomFoodResponse(BaseModel):
    id: int
    name: str
    category: str
    calories: float
    protein: float
    fat: float
    carbs: float
    unit: str

    model_config = ConfigDict(from_attributes=True)
