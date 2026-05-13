"""路由聚合模块"""
from routers.auth import router as auth_router
from routers.users import router as users_router
from routers.foods import router as foods_router
from routers.diet import router as diet_router
from routers.exercise import router as exercise_router
from routers.weight import router as weight_router

routers = [
    auth_router,
    users_router,
    foods_router,
    diet_router,
    exercise_router,
    weight_router,
]
