"""
用户模型

定义用户表和相关的枚举类型。
每个微信用户在小程序中有一条用户记录，存储身体数据、健身目标和热量预算。
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Enum as SAEnum
from datetime import datetime
import enum

from database import Base


class Gender(str, enum.Enum):
    """性别枚举"""
    male = "male"      # 男
    female = "female"  # 女


class Goal(str, enum.Enum):
    """健身目标枚举"""
    lose = "lose"          # 减脂：制造热量缺口
    gain = "gain"          # 增肌：制造热量盈余
    maintain = "maintain"  # 维持：保持当前体重


class MealType(str, enum.Enum):
    """餐别枚举"""
    breakfast = "breakfast"  # 早餐
    lunch = "lunch"          # 午餐
    dinner = "dinner"        # 晚餐
    snack = "snack"          # 加餐


class User(Base):
    """
    用户表

    存储用户的基本信息、身体数据、健身目标和热量预算。
    通过 openid 与微信账号一一对应。

    字段说明：
    - openid: 微信用户唯一标识，通过 wx.login() 获取
    - activity_level: 活动系数（1.2=久坐, 1.375=轻度, 1.55=中度, 1.725=高度, 1.9=极高）
    - daily_calorie_target: 每日推荐摄入热量(kcal)，由 BMR × 活动系数 + 目标调整得出
    - protein/fat/carbs_target: 每日三大营养素目标(g)
    """
    __tablename__ = "users"

    # 主键
    id = Column(Integer, primary_key=True, autoincrement=True)

    # 微信相关
    openid = Column(String(128), unique=True, nullable=False, index=True)  # 微信用户唯一标识
    nickname = Column(String(64), default="")       # 微信昵称
    avatar_url = Column(String(512), default="")    # 头像 URL

    # 基本身体数据
    gender = Column(SAEnum(Gender), default=Gender.male)  # 性别
    age = Column(Integer, default=25)                      # 年龄
    height = Column(Float, default=170.0)                  # 身高(cm)
    current_weight = Column(Float, default=70.0)           # 当前体重(kg)
    target_weight = Column(Float, default=65.0)            # 目标体重(kg)

    # 健身目标
    goal = Column(SAEnum(Goal), default=Goal.lose)          # 目标类型
    activity_level = Column(Float, default=1.55)            # 活动系数

    # 每日预算（由系统根据身体数据自动计算，用户也可手动修改）
    daily_calorie_target = Column(Integer, default=2000)    # 每日热量目标(kcal)
    protein_target = Column(Float, default=0.0)             # 蛋白质目标(g)
    fat_target = Column(Float, default=0.0)                 # 脂肪目标(g)
    carbs_target = Column(Float, default=0.0)               # 碳水目标(g)

    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
