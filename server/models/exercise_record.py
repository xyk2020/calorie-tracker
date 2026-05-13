"""
运动记录模型

定义用户每日运动记录表。
每条记录对应一次运动：做了什么运动、多久、MET 值、消耗了多少热量。
"""

from sqlalchemy import Column, Integer, String, Float, Date, DateTime

from database import Base
from datetime import datetime, date


class ExerciseRecord(Base):
    """
    运动记录表

    记录用户每次运动的详细信息。

    消耗热量由前端根据公式计算后传入：
    热量(kcal) = MET × 体重(kg) × 时长(h)

    热量和 MET 冗余存储，保证历史记录的数据稳定性。
    """
    __tablename__ = "exercise_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=False, index=True)     # 用户ID

    # 运动信息（冗余存储）
    exercise_name = Column(String(128), nullable=False)        # 运动名称
    exercise_id = Column(Integer, nullable=True)               # 关联的运动ID（可选）

    # 运动数据
    duration = Column(Integer, nullable=False)                 # 时长(分钟)
    met = Column(Float, nullable=False)                        # MET 代谢当量值
    calories = Column(Float, nullable=False)                   # 消耗热量(kcal)

    # 日期
    record_date = Column(Date, default=date.today, index=True)  # 记录日期
    created_at = Column(DateTime, default=datetime.utcnow)      # 创建时间
