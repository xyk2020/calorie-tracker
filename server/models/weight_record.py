"""
体重记录模型

定义用户体重记录表。
每次记录体重时同时更新 User 表中的 current_weight，确保热量计算使用最新数据。
"""

from sqlalchemy import Column, Integer, Float, Date, DateTime

from database import Base
from datetime import datetime, date


class WeightRecord(Base):
    """
    体重记录表

    存储用户每次体重测量的记录，用于绘制体重趋势图。

    添加记录时会同步更新 User.current_weight，
    确保 BMR 和运动消耗热量计算始终使用最新体重。
    """
    __tablename__ = "weight_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=False, index=True)     # 用户ID
    weight = Column(Float, nullable=False)                     # 体重(kg)
    record_date = Column(Date, default=date.today, index=True)  # 记录日期
    created_at = Column(DateTime, default=datetime.utcnow)      # 创建时间
