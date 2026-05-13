from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import date


# ---------- User ----------
class UserProfileUpdate(BaseModel):
    nickname: Optional[str] = None
    avatar_url: Optional[str] = None
    gender: Optional[str] = None
    age: Optional[int] = None
    height: Optional[float] = None
    current_weight: Optional[float] = None
    target_weight: Optional[float] = None
    goal: Optional[str] = None
    activity_level: Optional[float] = None
    daily_calorie_target: Optional[int] = None
    protein_target: Optional[float] = None
    fat_target: Optional[float] = None
    carbs_target: Optional[float] = None


class UserProfileResponse(BaseModel):
    id: int
    nickname: str
    avatar_url: str
    gender: str
    age: int
    height: float
    current_weight: float
    target_weight: float
    goal: str
    activity_level: float
    daily_calorie_target: int
    protein_target: float
    fat_target: float
    carbs_target: float

    model_config = ConfigDict(from_attributes=True)


class DailySummaryResponse(BaseModel):
    date: date
    calorie_target: int
    calories_in: float
    calories_out: float
    bmr: float
    net_calories: float
    protein_total: float
    fat_total: float
    carbs_total: float
    protein_target: float
    fat_target: float
    carbs_target: float
    exercise_minutes: int
    exercise_count: int


# ---------- Auth ----------
class LoginRequest(BaseModel):
    code: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
