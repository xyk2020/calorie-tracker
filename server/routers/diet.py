"""
饮食记录 API 路由

提供每日饮食记录的增删改查：
- GET    /api/diet/records：获取某日饮食记录列表
- POST   /api/diet/records：添加一条饮食记录
- PUT    /api/diet/records/{id}：修改饮食记录
- DELETE /api/diet/records/{id}：删除饮食记录
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import date

from database import get_db
from models.user import User
from models.diet_record import DietRecord
from models.user import MealType
from schemas.diet import (
    DietRecordCreate, DietRecordUpdate,
    DietRecordResponse, DietRecordListResponse,
)
from middleware.auth import get_current_user

router = APIRouter(prefix="/api/diet", tags=["饮食记录"])


@router.get("/records", response_model=DietRecordListResponse)
def get_diet_records(
    record_date: date = Query(..., description="日期，格式 YYYY-MM-DD"),
    meal_type: str = Query(None, description="筛选餐别：breakfast/lunch/dinner/snack"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    获取指定日期的饮食记录列表

    可按餐别筛选（早餐/午餐/晚餐/加餐）。
    返回该日的所有记录以及总热量、总营养素的汇总。
    """
    query = db.query(DietRecord).filter(
        DietRecord.user_id == user.id,
        DietRecord.record_date == record_date,
    )
    if meal_type:
        query = query.filter(DietRecord.meal_type == meal_type)

    records = query.order_by(DietRecord.created_at.desc()).all()

    # 汇总计算
    total_calories = round(sum(r.calories for r in records), 1)
    total_protein = round(sum(r.protein for r in records), 1)
    total_fat = round(sum(r.fat for r in records), 1)
    total_carbs = round(sum(r.carbs for r in records), 1)

    return DietRecordListResponse(
        items=[DietRecordResponse.model_validate(r) for r in records],
        total_calories=total_calories,
        total_protein=total_protein,
        total_fat=total_fat,
        total_carbs=total_carbs,
    )


@router.post("/records", response_model=DietRecordResponse)
def create_diet_record(
    data: DietRecordCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    添加一条饮食记录

    记录内容包括：食物名称、份量、热量、营养素、餐别、日期。
    热量 = 食物的每单位热量 × (份量 / 食物的基准单位)
    """
    record = DietRecord(
        user_id=user.id,
        food_id=data.food_id,
        food_name=data.food_name,
        amount=data.amount,
        unit=data.unit,
        calories=data.calories,
        protein=data.protein,
        fat=data.fat,
        carbs=data.carbs,
        meal_type=MealType(data.meal_type),
        record_date=data.record_date,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.put("/records/{record_id}", response_model=DietRecordResponse)
def update_diet_record(
    record_id: int,
    data: DietRecordUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    修改一条饮食记录

    只能修改自己的记录。
    支持部分更新（只传要改的字段）。
    """
    record = db.query(DietRecord).filter(
        DietRecord.id == record_id,
        DietRecord.user_id == user.id,
    ).first()
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")

    update_data = data.model_dump(exclude_unset=True)
    if "meal_type" in update_data:
        update_data["meal_type"] = MealType(update_data["meal_type"])

    for field, value in update_data.items():
        setattr(record, field, value)

    db.commit()
    db.refresh(record)
    return record


@router.delete("/records/{record_id}")
def delete_diet_record(
    record_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """删除一条饮食记录（只能删除自己的）"""
    record = db.query(DietRecord).filter(
        DietRecord.id == record_id,
        DietRecord.user_id == user.id,
    ).first()
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")

    db.delete(record)
    db.commit()
    return {"message": "已删除"}
