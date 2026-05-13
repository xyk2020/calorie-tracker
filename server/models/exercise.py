"""
运动模型

定义运动项目数据表。
存储运动名称和 MET 值（代谢当量），用于计算运动消耗热量。
"""

from sqlalchemy import Column, Integer, String, Float

from database import Base


class Exercise(Base):
    """
    运动项目表

    存储运动名称和 MET 值。
    MET (Metabolic Equivalent of Task，代谢当量)：
    - 1 MET = 安静坐着时的能量消耗（约 1 kcal/kg/h）
    - 跑步(8km/h) MET=8.0，即消耗是静坐的 8 倍

    消耗热量公式：热量(kcal) = MET × 体重(kg) × 时长(h)

    所有运动项目为系统预置，所有用户共用。
    """
    __tablename__ = "exercises"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(128), nullable=False, index=True)  # 运动名称，建索引加速搜索
    category = Column(String(32), default="其他")            # 分类：跑步/游泳/力量/球类等
    met = Column(Float, nullable=False)                      # MET 代谢当量值
    unit = Column(String(16), default="分钟")                # 计时单位
