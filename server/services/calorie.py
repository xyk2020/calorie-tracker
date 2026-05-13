"""
热量计算服务模块

负责所有热量相关的核心计算逻辑：
- 基础代谢率 (BMR) - Mifflin-St Jeor 公式
- 每日热量目标 - BMR × 活动系数 + 目标调整
- 运动消耗热量 - MET × 体重 × 时间
- 营养素目标推荐 - 根据目标(减脂/增肌/维持)分配三大营养素比例
"""

def calculate_bmr(
    weight: float,   # 体重(kg)
    height: float,   # 身高(cm)
    age: int,        # 年龄
    gender: str      # 性别: "male" / "female"
) -> float:
    """
    使用 Mifflin-St Jeor 公式计算基础代谢率

    该公式是目前公认最准确的 BMR 估算公式之一，由美国营养学会推荐。

    公式：
    - 男性：BMR = 10 × 体重(kg) + 6.25 × 身高(cm) - 5 × 年龄 - 5 + 161 的修正
      实际：BMR = 10 × 体重 + 6.25 × 身高 - 5 × 年龄 + 5
    - 女性：BMR = 10 × 体重 + 6.25 × 身高 - 5 × 年龄 - 161

    返回：每日基础代谢热量(kcal)
    """
    bmr = 10 * weight + 6.25 * height - 5 * age
    if gender == "male":
        bmr += 5
    else:
        bmr -= 161
    return round(bmr, 1)


# 活动系数对照表
# 1.2  - 久坐少动（几乎不运动，办公室工作）
# 1.375 - 轻度活动（每周运动 1-3 天）
# 1.55  - 中度活动（每周运动 3-5 天）
# 1.725 - 高度活动（每周运动 6-7 天）
# 1.9   - 极高活动（体力劳动者 + 每天高强度训练）
ACTIVITY_LEVELS = {
    1.2: "久坐少动",
    1.375: "轻度活动",
    1.55: "中度活动",
    1.725: "高度活动",
    1.9: "极高活动",
}


def calculate_daily_calorie_target(
    bmr: float,              # 基础代谢率
    activity_level: float,   # 活动系数 (1.2 ~ 1.9)
    goal: str               # 目标: "lose"(减脂) / "gain"(增肌) / "maintain"(维持)
) -> int:
    """
    根据 BMR、活动量和目标计算每日热量摄入目标

    维持体重：TDEE = BMR × 活动系数
    减脂：TDEE - 500kcal（制造约 500kcal 热量缺口，每周约减 0.5kg）
    增肌：TDEE + 300kcal（制造约 300kcal 热量盈余，支持肌肉合成）
    """
    # 每日总能量消耗 (Total Daily Energy Expenditure)
    tdee = bmr * activity_level

    if goal == "lose":
        target = tdee - 500
    elif goal == "gain":
        target = tdee + 300
    else:
        target = tdee

    return max(1200, int(target))  # 不低于 1200kcal，保证基本营养需求


def calculate_exercise_calories(
    met: float,    # 运动的 MET 值（代谢当量）
    weight: float, # 体重(kg)
    duration: int  # 运动时长(分钟)
) -> float:
    """
    根据 MET 值计算运动消耗热量

    公式：消耗热量(kcal) = MET × 体重(kg) × 时长(小时)

    MET (Metabolic Equivalent of Task)：
    - 1 MET = 静坐时的能量消耗（约 1 kcal/kg/h）
    - 例如跑步(8km/h) MET=8.0，即消耗是静坐的 8 倍

    示例：70kg 的人跑步(8km/h) 30 分钟
    = 8.0 × 70 × 0.5 = 280 kcal
    """
    hours = duration / 60.0
    return round(met * weight * hours, 1)


def calculate_macro_targets(
    daily_calories: int,  # 每日热量目标(kcal)
    goal: str             # 目标: "lose" / "gain" / "maintain"
) -> dict:
    """
    根据热量目标和健身目标，推荐三大营养素的每日摄入量

    营养素热量换算：
    - 蛋白质：4 kcal/g
    - 脂肪：9 kcal/g
    - 碳水：4 kcal/g

    推荐比例（按热量占比）：
    - 减脂：蛋白质 35%、脂肪 25%、碳水 40%（高蛋白保肌）
    - 增肌：蛋白质 30%、脂肪 20%、碳水 50%（充足碳水供能）
    - 维持：蛋白质 25%、脂肪 30%、碳水 45%（均衡）
    """
    if goal == "lose":
        protein_pct = 0.35   # 高蛋白保留肌肉
        fat_pct = 0.25
        carbs_pct = 0.40
    elif goal == "gain":
        protein_pct = 0.30
        fat_pct = 0.20       # 控制脂肪增长
        carbs_pct = 0.50     # 碳水提供训练能量
    else:
        protein_pct = 0.25
        fat_pct = 0.30
        carbs_pct = 0.45

    return {
        "protein": round(daily_calories * protein_pct / 4, 1),   # 蛋白质克数
        "fat": round(daily_calories * fat_pct / 9, 1),           # 脂肪克数
        "carbs": round(daily_calories * carbs_pct / 4, 1),       # 碳水克数
    }
