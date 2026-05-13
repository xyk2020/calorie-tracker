"""
食物模型

定义食物数据表。
包含系统预置食物（所有用户共用）和用户自定义食物（仅创建者可见）。
"""

from sqlalchemy import Column, Integer, String, Float, Boolean

from database import Base


class Food(Base):
    """
    食物表

    存储食物名称和营养信息（每单位的热量、蛋白质、脂肪、碳水）。
    分为两类：
    1. 系统预置食物（is_custom=False, user_id=None）：所有用户可搜索
    2. 用户自定义食物（is_custom=True, user_id=创建者ID）：仅创建者可搜索

    热量单位：kcal（千卡）
    营养素单位：g（克）
    """
    __tablename__ = "foods"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(128), nullable=False, index=True)  # 食物名称，建索引加速搜索
    category = Column(String(32), default="其他")            # 分类：主食/肉类/蔬菜/水果/零食等
    calories = Column(Float, nullable=False)                 # 热量(kcal/单位)
    protein = Column(Float, default=0.0)                     # 蛋白质(g/单位)
    fat = Column(Float, default=0.0)                         # 脂肪(g/单位)
    carbs = Column(Float, default=0.0)                       # 碳水(g/单位)
    unit = Column(String(16), default="100g")                # 基准单位（100g/100ml/个/碗等）
    is_custom = Column(Boolean, default=False)               # 是否为用户自定义
    user_id = Column(Integer, nullable=True, index=True)     # 自定义食物的创建者ID
