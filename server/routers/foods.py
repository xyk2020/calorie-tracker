"""
食物相关 API 路由

提供食物搜索和自定义食物功能：
- GET  /api/foods/search：搜索食物（支持关键字模糊匹配）
- GET  /api/foods/{id}：获取食物详情
- POST /api/foods/custom：创建用户自定义食物
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_

from database import get_db
from models.user import User
from models.food import Food
from schemas.food import FoodResponse, FoodSearchResult, CustomFoodCreate, CustomFoodResponse
from middleware.auth import get_current_user

router = APIRouter(prefix="/api/foods", tags=["食物"])


@router.get("/categories")
def food_categories():
    """返回所有食物分类及对应的图标"""
    return {
        "categories": [
            {"name": "主食", "icon": "🍚", "color": "#FF9800"},
            {"name": "肉类", "icon": "🥩", "color": "#F44336"},
            {"name": "水产", "icon": "🐟", "color": "#2196F3"},
            {"name": "蛋奶", "icon": "🥚", "color": "#FFC107"},
            {"name": "蔬菜", "icon": "🥬", "color": "#4CAF50"},
            {"name": "水果", "icon": "🍎", "color": "#E91E63"},
            {"name": "坚果", "icon": "🥜", "color": "#795548"},
            {"name": "零食", "icon": "🍪", "color": "#FF5722"},
            {"name": "饮品", "icon": "🥤", "color": "#00BCD4"},
            {"name": "中餐", "icon": "🍳", "color": "#FF6F00"},
            {"name": "速食", "icon": "🍝", "color": "#607D8B"},
            {"name": "调味品", "icon": "🧂", "color": "#9E9E9E"},
            {"name": "补剂", "icon": "💊", "color": "#673AB7"},
            {"name": "其他", "icon": "📦", "color": "#78909C"},
        ]
    }


@router.get("/search", response_model=FoodSearchResult)
def search_foods(
    keyword: str = Query("", description="搜索关键词"),
    category: str = Query("", description="分类筛选，空为全部"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    """
    搜索食物

    支持按名称模糊搜索系统预置食物和用户自定义食物。
    关键词为空时返回全部食物列表。

    示例：
    - /api/foods/search?keyword=鸡蛋 → 搜索包含"鸡蛋"的食物
    - /api/foods/search?keyword= → 返回全部食物
    """
    query = db.query(Food).filter(
        # 只搜索系统预置食物和当前用户的自定义食物
        or_(Food.is_custom == False, Food.user_id == _user.id)
    )

    if category:
        query = query.filter(Food.category == category)

    if keyword:
        # 使用 LIKE 模糊匹配食物名称
        query = query.filter(Food.name.contains(keyword))

    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()

    return FoodSearchResult(
        items=[FoodResponse.model_validate(item) for item in items],
        total=total,
    )


@router.get("/{food_id}", response_model=FoodResponse)
def get_food(
    food_id: int,
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    """获取单个食物的详细信息"""
    food = db.query(Food).filter(Food.id == food_id).first()
    if not food:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="食物不存在")
    return food


@router.post("/custom", response_model=CustomFoodResponse)
def create_custom_food(
    data: CustomFoodCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    创建自定义食物

    当用户吃了数据库中找不到的食物时，可以手动创建。
    自定义食物只对创建者可见。
    """
    food = Food(
        name=data.name,
        category=data.category,
        calories=data.calories,
        protein=data.protein,
        fat=data.fat,
        carbs=data.carbs,
        unit=data.unit,
        is_custom=True,
        user_id=user.id,
    )
    db.add(food)
    db.commit()
    db.refresh(food)
    return food
