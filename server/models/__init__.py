"""
模型包初始化

统一导出所有 ORM 模型和 Base 基类，
方便其他模块通过 from models import User, Food, ... 方式导入。
"""

from models.user import User
from models.food import Food
from models.exercise import Exercise
from models.diet_record import DietRecord
from models.exercise_record import ExerciseRecord
from models.weight_record import WeightRecord
from database import Base

__all__ = [
    "User", "Food", "Exercise",
    "DietRecord", "ExerciseRecord", "WeightRecord",
    "Base",
]
