"""
数据分析服务模块

负责聚合用户的饮食、运动和体重数据，生成周报、月报和趋势分析。
"""

from sqlalchemy.orm import Session
from datetime import date, timedelta
from typing import Optional

from models.diet_record import DietRecord
from models.exercise_record import ExerciseRecord
from models.weight_record import WeightRecord
from models.user import User


def get_weekly_report(db: Session, user_id: int, week_start: date) -> dict:
    """
    生成一周数据分析报告

    包含：
    - 本周每日的平均摄入/消耗/净热量
    - 蛋白质、脂肪、碳水日均摄入
    - 总运动时长
    - 体重变化（如果本周有记录）
    - 每日明细数据（供前端画趋势图）
    """
    week_end = week_start + timedelta(days=6)
    daily_items = []

    # 按天汇总饮食和运动数据
    current = week_start
    while current <= week_end:
        # 当天的饮食记录
        day_diets = db.query(DietRecord).filter(
            DietRecord.user_id == user_id,
            DietRecord.record_date == current
        ).all()
        calories_in = sum(r.calories for r in day_diets)
        protein = sum(r.protein for r in day_diets)
        fat = sum(r.fat for r in day_diets)
        carbs = sum(r.carbs for r in day_diets)

        # 当天的运动记录
        day_exercises = db.query(ExerciseRecord).filter(
            ExerciseRecord.user_id == user_id,
            ExerciseRecord.record_date == current
        ).all()
        calories_out = sum(r.calories for r in day_exercises)
        exercise_minutes = sum(r.duration for r in day_exercises)

        daily_items.append({
            "date": current.isoformat(),
            "calories_in": round(calories_in, 1),
            "calories_out": round(calories_out, 1),
            "net_calories": round(calories_in - calories_out, 1),
            "protein": round(protein, 1),
            "fat": round(fat, 1),
            "carbs": round(carbs, 1),
            "exercise_minutes": exercise_minutes,
        })
        current += timedelta(days=1)

    # 计算整周平均值
    days_with_data = sum(1 for d in daily_items if d["calories_in"] > 0 or d["calories_out"] > 0)
    if days_with_data == 0:
        days_with_data = 1  # 避免除零

    avg_calories_in = round(sum(d["calories_in"] for d in daily_items) / days_with_data, 1)
    avg_calories_out = round(sum(d["calories_out"] for d in daily_items) / days_with_data, 1)
    avg_net = round(sum(d["net_calories"] for d in daily_items) / days_with_data, 1)
    avg_protein = round(sum(d["protein"] for d in daily_items) / days_with_data, 1)
    avg_fat = round(sum(d["fat"] for d in daily_items) / days_with_data, 1)
    avg_carbs = round(sum(d["carbs"] for d in daily_items) / days_with_data, 1)
    total_exercise_minutes = sum(d["exercise_minutes"] for d in daily_items)

    # 体重变化（取本周最早和最晚的记录）
    week_weights = db.query(WeightRecord).filter(
        WeightRecord.user_id == user_id,
        WeightRecord.record_date >= week_start,
        WeightRecord.record_date <= week_end
    ).order_by(WeightRecord.record_date.asc()).all()

    avg_weight = None
    weight_change = None
    if week_weights:
        avg_weight = round(sum(w.weight for w in week_weights) / len(week_weights), 1)
        if len(week_weights) >= 2:
            weight_change = round(week_weights[-1].weight - week_weights[0].weight, 1)

    return {
        "week_start": week_start,
        "week_end": week_end,
        "avg_calories_in": avg_calories_in,
        "avg_calories_out": avg_calories_out,
        "avg_net_calories": avg_net,
        "avg_protein": avg_protein,
        "avg_fat": avg_fat,
        "avg_carbs": avg_carbs,
        "total_exercise_minutes": total_exercise_minutes,
        "avg_weight": avg_weight,
        "weight_change": weight_change,
        "daily_items": daily_items,
    }


def get_weight_trend(db: Session, user_id: int, days: int = 30) -> dict:
    """
    获取体重变化趋势

    返回最近 N 天的体重记录列表和统计摘要，
    供前端绘制体重折线图。
    """
    start_date = date.today() - timedelta(days=days)
    records = db.query(WeightRecord).filter(
        WeightRecord.user_id == user_id,
        WeightRecord.record_date >= start_date
    ).order_by(WeightRecord.record_date.asc()).all()

    if not records:
        return {
            "records": [],
            "min_weight": 0,
            "max_weight": 0,
            "avg_weight": 0,
            "total_change": 0,
        }

    weights = [r.weight for r in records]
    total_change = round(weights[-1] - weights[0], 1)
    return {
        "records": [
            {
                "id": r.id,
                "weight": r.weight,
                "record_date": r.record_date.isoformat(),
                "created_at": r.created_at.isoformat(),
            }
            for r in records
        ],
        "min_weight": round(min(weights), 1),
        "max_weight": round(max(weights), 1),
        "avg_weight": round(sum(weights) / len(weights), 1),
        "total_change": total_change,
    }
