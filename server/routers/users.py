"""
用户相关 API 路由

提供用户个人资料的查询和更新：
- GET  /api/user/profile：获取用户资料
- PUT  /api/user/profile：更新用户资料
- GET  /api/user/daily-summary：获取今日热量汇总
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date

from database import get_db
from models.user import User
from models.diet_record import DietRecord
from models.exercise_record import ExerciseRecord
from schemas.user import UserProfileUpdate, UserProfileResponse, DailySummaryResponse
from middleware.auth import get_current_user
from services.calorie import calculate_bmr, calculate_daily_calorie_target, calculate_macro_targets

router = APIRouter(prefix="/api/user", tags=["用户"])


@router.get("/profile", response_model=UserProfileResponse)
def get_profile(
    user: User = Depends(get_current_user),
):
    """
    获取当前用户的个人资料

    包括身体数据（身高、体重、年龄等）、
    健身目标（减脂/增肌/维持）、
    每日热量和营养素目标。
    """
    return user


@router.put("/profile", response_model=UserProfileResponse)
def update_profile(
    data: UserProfileUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    更新用户个人资料

    支持部分更新（只传要修改的字段即可）。
    如果修改了体重、目标或活动系数，
    会自动重新计算 BMR、每日热量目标和营养素推荐。
    """
    # 只更新用户传了值的字段
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)

    # 如果修改了影响热量目标的关键参数，自动重新计算
    weight_changed = "current_weight" in update_data
    goal_changed = "goal" in update_data
    activity_changed = "activity_level" in update_data

    if weight_changed or goal_changed or activity_changed:
        # 重新计算 BMR
        bmr = calculate_bmr(
            weight=user.current_weight,
            height=user.height,
            age=user.age,
            gender=user.gender.value if hasattr(user.gender, 'value') else user.gender,
        )
        # 重新计算每日热量目标
        goal = user.goal.value if hasattr(user.goal, 'value') else user.goal
        user.daily_calorie_target = calculate_daily_calorie_target(
            bmr, user.activity_level, goal
        )
        # 重新计算营养素目标
        macros = calculate_macro_targets(user.daily_calorie_target, goal)
        user.protein_target = macros["protein"]
        user.fat_target = macros["fat"]
        user.carbs_target = macros["carbs"]

    db.commit()
    db.refresh(user)
    return user


@router.get("/daily-summary", response_model=DailySummaryResponse)
def daily_summary(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    获取今日热量汇总

    汇总内容包括：
    - 摄入热量、蛋白质、脂肪、碳水（来自饮食记录）
    - 消耗热量、运动时长、运动次数（来自运动记录）
    - BMR 和净热量差（摄入 - 消耗）
    - 各营养素目标对比
    """
    today = date.today()

    # 查询今日饮食记录
    diet_records = db.query(DietRecord).filter(
        DietRecord.user_id == user.id,
        DietRecord.record_date == today
    ).all()

    calories_in = sum(r.calories for r in diet_records)
    protein_total = sum(r.protein for r in diet_records)
    fat_total = sum(r.fat for r in diet_records)
    carbs_total = sum(r.carbs for r in diet_records)

    # 查询今日运动记录
    exercise_records = db.query(ExerciseRecord).filter(
        ExerciseRecord.user_id == user.id,
        ExerciseRecord.record_date == today
    ).all()

    calories_out = sum(r.calories for r in exercise_records)
    exercise_minutes = sum(r.duration for r in exercise_records)

    # 计算 BMR
    gender = user.gender.value if hasattr(user.gender, 'value') else user.gender
    bmr = calculate_bmr(user.current_weight, user.height, user.age, gender)

    # 净热量 = 摄入 - 消耗（这里用运动消耗，不包含 BMR，
    # 给用户展示的是"吃 - 动"的净值）
    net_calories = round(calories_in - calories_out, 1)

    return DailySummaryResponse(
        date=today,
        calorie_target=user.daily_calorie_target,
        calories_in=round(calories_in, 1),
        calories_out=round(calories_out, 1),
        bmr=bmr,
        net_calories=net_calories,
        protein_total=round(protein_total, 1),
        fat_total=round(fat_total, 1),
        carbs_total=round(carbs_total, 1),
        protein_target=user.protein_target,
        fat_target=user.fat_target,
        carbs_target=user.carbs_target,
        exercise_minutes=exercise_minutes,
        exercise_count=len(exercise_records),
    )
