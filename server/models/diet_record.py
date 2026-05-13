"""
饮食记录模型

定义用户每日饮食记录表。
每条记录对应一次进食：什么食物、吃了多少、在哪个餐别、摄入了多少热量和营养素。
"""

from sqlalchemy import Column, Integer, String, Float, Date, DateTime, Enum as SAEnum

from models.user import MealType
from database import Base
from datetime import datetime, date


class DietRecord(Base):
    """
    饮食记录表

    记录用户每次进食的详细信息。
    热量和营养素 = 食物的每单位营养值 × (份量 / 食物的基准单位)

    示例：吃了 200g 白米饭
    - amount=200, unit="g"
    - calories = 116 × (200/100) = 232 kcal
    - protein = 2.6 × (200/100) = 5.2g
    """
    __tablename__ = "diet_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=False, index=True)     # 用户ID

    # 食物信息（冗余存储，保证即使用户修改了食物库数据，历史记录不变）
    food_name = Column(String(128), nullable=False)            # 食物名称
    food_id = Column(Integer, nullable=True)                   # 关联的食物ID（可选）

    # 份量与单位
    amount = Column(Float, nullable=False)                     # 份量
    unit = Column(String(16), default="g")                     # 单位

    # 营养素（按实际份量计算后的值）
    calories = Column(Float, nullable=False)                   # 热量(kcal)
    protein = Column(Float, default=0.0)                       # 蛋白质(g)
    fat = Column(Float, default=0.0)                           # 脂肪(g)
    carbs = Column(Float, default=0.0)                         # 碳水(g)

    # 餐别与日期
    meal_type = Column(SAEnum(MealType), default=MealType.lunch)  # 餐别
    record_date = Column(Date, default=date.today, index=True)    # 记录日期，建索引加速按日查询
    created_at = Column(DateTime, default=datetime.utcnow)         # 创建时间
