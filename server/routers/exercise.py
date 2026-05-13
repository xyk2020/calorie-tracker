"""
运动记录 API 路由

提供运动项目的搜索和运动记录的增删改查：
- GET    /api/exercises/search：搜索运动项目
- GET    /api/exercises/{id}：获取运动详情
- GET    /api/exercise/records：获取某日运动记录
- POST   /api/exercise/records：添加运动记录
- DELETE /api/exercise/records/{id}：删除运动记录
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import date

from database import get_db
from models.user import User
from models.exercise import Exercise
from models.exercise_record import ExerciseRecord
from schemas.exercise import (
    ExerciseResponse, ExerciseSearchResult,
    ExerciseRecordCreate, ExerciseRecordResponse, ExerciseRecordListResponse,
)
from middleware.auth import get_current_user

router = APIRouter(prefix="/api", tags=["运动"])


@router.get("/exercises/categories")
def exercise_categories():
    """返回所有运动分类及对应的图标"""
    return {
        "categories": [
            {"name": "跑步", "icon": "🏃", "color": "#FF5722"},
            {"name": "步行", "icon": "🚶", "color": "#8BC34A"},
            {"name": "游泳", "icon": "🏊", "color": "#2196F3"},
            {"name": "骑行", "icon": "🚴", "color": "#FF9800"},
            {"name": "有氧", "icon": "💓", "color": "#E91E63"},
            {"name": "力量", "icon": "🏋️", "color": "#F44336"},
            {"name": "瑜伽", "icon": "🧘", "color": "#9C27B0"},
            {"name": "武术", "icon": "🥊", "color": "#3F51B5"},
            {"name": "球类", "icon": "⚽", "color": "#4CAF50"},
            {"name": "户外", "icon": "🏔️", "color": "#607D8B"},
            {"name": "舞蹈", "icon": "💃", "color": "#FF4081"},
            {"name": "日常", "icon": "🏠", "color": "#795548"},
        ]
    }


# ===== 运动项目搜索 =====


@router.get("/exercises/search", response_model=ExerciseSearchResult)
def search_exercises(
    keyword: str = Query("", description="搜索关键词"),
    category: str = Query("", description="分类筛选，空为全部"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    """
    搜索运动项目

    支持按运动名称模糊搜索和分类筛选。
    所有运动数据为系统预置，所有用户共用同一份运动库。

    示例：
    - /api/exercises/search?keyword=跑步 → 搜索包含"跑步"的运动
    - /api/exercises/search?category=力量 → 筛选力量类运动
    """
    query = db.query(Exercise)
    if category:
        query = query.filter(Exercise.category == category)
    if keyword:
        query = query.filter(Exercise.name.contains(keyword))

    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()

    return ExerciseSearchResult(
        items=[ExerciseResponse.model_validate(item) for item in items],
        total=total,
    )


@router.get("/exercises/{exercise_id}", response_model=ExerciseResponse)
def get_exercise(
    exercise_id: int,
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    """获取单个运动项目的详细信息（MET值等）"""
    exercise = db.query(Exercise).filter(Exercise.id == exercise_id).first()
    if not exercise:
        raise HTTPException(status_code=404, detail="运动项目不存在")
    return exercise


# ===== 运动记录 CRUD =====


@router.get("/exercise/records", response_model=ExerciseRecordListResponse)
def get_exercise_records(
    record_date: date = Query(..., description="日期，格式 YYYY-MM-DD"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    获取指定日期的运动记录列表

    返回该日所有运动记录及汇总数据（总消耗、总时长、总次数）。
    """
    records = db.query(ExerciseRecord).filter(
        ExerciseRecord.user_id == user.id,
        ExerciseRecord.record_date == record_date,
    ).order_by(ExerciseRecord.created_at.desc()).all()

    total_calories = round(sum(r.calories for r in records), 1)
    total_duration = sum(r.duration for r in records)

    return ExerciseRecordListResponse(
        items=[ExerciseRecordResponse.model_validate(r) for r in records],
        total_calories=total_calories,
        total_duration=total_duration,
        total_count=len(records),
    )


@router.post("/exercise/records", response_model=ExerciseRecordResponse)
def create_exercise_record(
    data: ExerciseRecordCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    添加一条运动记录

    热量消耗建议由前端根据公式计算后传入：
    消耗热量(kcal) = MET × 体重(kg) × 时长(h)

    前端调用此接口时可同时将计算结果传入 calories 字段。
    """
    record = ExerciseRecord(
        user_id=user.id,
        exercise_id=data.exercise_id,
        exercise_name=data.exercise_name,
        duration=data.duration,
        met=data.met,
        calories=data.calories,
        record_date=data.record_date,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.delete("/exercise/records/{record_id}")
def delete_exercise_record(
    record_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """删除一条运动记录（只能删除自己的）"""
    record = db.query(ExerciseRecord).filter(
        ExerciseRecord.id == record_id,
        ExerciseRecord.user_id == user.id,
    ).first()
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")

    db.delete(record)
    db.commit()
    return {"message": "已删除"}
