"""
预置数据导入脚本

将 seed_data 中的 JSON 数据导入到 MySQL 数据库。
首次部署时运行一次即可。

使用方式：
    cd server
    python seed_data/seed.py
"""

import json
import os
import sys

# 将 server 目录加入 Python 路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import SessionLocal, engine, Base
from models.food import Food
from models.exercise import Exercise


def seed_foods():
    """导入食物数据（如果表中没有数据才导入）"""
    db = SessionLocal()
    try:
        existing = db.query(Food).count()
        if existing > 0:
            print(f"食物表已有 {existing} 条数据，跳过导入")
            return

        # 读取 foods.json
        json_path = os.path.join(os.path.dirname(__file__), "foods.json")
        with open(json_path, "r", encoding="utf-8") as f:
            foods = json.load(f)

        # 批量插入
        for item in foods:
            food = Food(
                name=item["name"],
                category=item["category"],
                calories=item["calories"],
                protein=item["protein"],
                fat=item["fat"],
                carbs=item["carbs"],
                unit=item["unit"],
                is_custom=False,  # 系统预置食物
            )
            db.add(food)

        db.commit()
        print(f"成功导入 {len(foods)} 条食物数据")
    finally:
        db.close()


def seed_exercises():
    """导入运动数据（如果表中没有数据才导入）"""
    db = SessionLocal()
    try:
        existing = db.query(Exercise).count()
        if existing > 0:
            print(f"运动表已有 {existing} 条数据，跳过导入")
            return

        # 读取 exercises.json
        json_path = os.path.join(os.path.dirname(__file__), "exercises.json")
        with open(json_path, "r", encoding="utf-8") as f:
            exercises = json.load(f)

        # 批量插入
        for item in exercises:
            exercise = Exercise(
                name=item["name"],
                category=item["category"],
                met=item["met"],
                unit="分钟",
            )
            db.add(exercise)

        db.commit()
        print(f"成功导入 {len(exercises)} 条运动数据")
    finally:
        db.close()


if __name__ == "__main__":
    # 确保数据库表已创建
    print("正在创建数据库表...")
    Base.metadata.create_all(bind=engine)
    print("数据库表创建完成")

    # 导入预置数据
    seed_foods()
    seed_exercises()
    print("预置数据导入完成！")
