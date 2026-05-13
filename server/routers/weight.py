"""
体重记录 & 数据分析 API 路由

体重记录：
- GET    /api/weight/records：获取体重记录
- POST   /api/weight/records：添加体重记录
- DELETE /api/weight/records/{id}：删除体重记录

数据分析：
- GET /api/analysis/weekly：获取周报
- GET /api/analysis/monthly：获取月报
- GET /api/analysis/trend：获取体重趋势
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import date, timedelta

from database import get_db
from models.user import User
from models.weight_record import WeightRecord
from schemas.analysis import (
    WeightRecordCreate, WeightRecordResponse,
    WeightTrendResponse, WeeklyReportResponse,
)
from middleware.auth import get_current_user
from services.analysis import get_weekly_report, get_weight_trend

router = APIRouter(prefix="/api", tags=["体重 & 分析"])


# ===== 体重记录 =====


@router.get("/weight/records", response_model=WeightTrendResponse)
def get_weight_records(
    days: int = Query(30, ge=7, le=365, description="查询最近多少天的数据"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    获取体重记录列表（最近 N 天）

    返回记录列表及统计摘要，供前端绘制体重趋势折线图。
    get_weight_trend 服务函数已完成数据查询和统计计算。
    """
    result = get_weight_trend(db, user.id, days)
    # 从服务层返回的原始记录构建 Pydantic 响应对象
    records = [
        WeightRecordResponse(
            id=r["id"],
            weight=r["weight"],
            record_date=r["record_date"],
            created_at=r.get("created_at", ""),
        )
        for r in result["records"]
    ]

    return WeightTrendResponse(
        records=records,
        min_weight=result["min_weight"],
        max_weight=result["max_weight"],
        avg_weight=result["avg_weight"],
        total_change=result["total_change"],
    )


@router.post("/weight/records", response_model=WeightRecordResponse)
def create_weight_record(
    data: WeightRecordCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    添加一条体重记录

    同时更新 User 表中的 current_weight 字段，
    确保热量计算使用的是最新体重数据。
    """
    # 创建体重记录
    record = WeightRecord(
        user_id=user.id,
        weight=data.weight,
        record_date=data.record_date,
    )
    db.add(record)

    # 同步更新用户当前体重
    user.current_weight = data.weight

    db.commit()
    db.refresh(record)
    return record


@router.delete("/weight/records/{record_id}")
def delete_weight_record(
    record_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """删除一条体重记录"""
    record = db.query(WeightRecord).filter(
        WeightRecord.id == record_id,
        WeightRecord.user_id == user.id,
    ).first()
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")

    db.delete(record)
    db.commit()
    return {"message": "已删除"}


# ===== 数据分析 =====


@router.get("/analysis/weekly", response_model=WeeklyReportResponse)
def weekly_report(
    week_start: date = Query(..., description="周起始日期，格式 YYYY-MM-DD，应为周一"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    获取一周的数据分析报告

    包含每日明细和整周汇总。
    前端传参示例：/api/analysis/weekly?week_start=2026-05-11（本周一）
    """
    report = get_weekly_report(db, user.id, week_start)
    return WeeklyReportResponse(**report)


@router.get("/analysis/trend")
def trend_data(
    days: int = Query(30, ge=7, le=365),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """获取体重趋势数据（与 /weight/records 接口类似，供首页图表使用）"""
    return get_weight_trend(db, user.id, days)
