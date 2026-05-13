"""
热量计算模块 — 单元测试

测试覆盖所有核心计算函数：
- calculate_bmr: Mifflin-St Jeor 公式
- calculate_daily_calorie_target: 每日热量目标
- calculate_exercise_calories: 运动消耗
- calculate_macro_targets: 营养素分配
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from services.calorie import (
    calculate_bmr,
    calculate_daily_calorie_target,
    calculate_exercise_calories,
    calculate_macro_targets,
)


class TestCalculateBMR:
    """基础代谢率计算测试"""

    def test_male_bmr(self):
        """男性 BMR 计算：公式 = 10*w + 6.25*h - 5*a + 5"""
        # 70kg, 175cm, 25岁男性
        bmr = calculate_bmr(weight=70, height=175, age=25, gender="male")
        expected = 10 * 70 + 6.25 * 175 - 5 * 25 + 5
        assert bmr == pytest.approx(expected, 0.1)

    def test_female_bmr(self):
        """女性 BMR 计算：公式 = 10*w + 6.25*h - 5*a - 161"""
        # 55kg, 160cm, 30岁女性
        bmr = calculate_bmr(weight=55, height=160, age=30, gender="female")
        expected = 10 * 55 + 6.25 * 160 - 5 * 30 - 161
        assert bmr == pytest.approx(expected, 0.1)

    def test_bmr_positive(self):
        """BMR 结果必须为正数"""
        bmr = calculate_bmr(weight=50, height=150, age=80, gender="female")
        assert bmr > 0

    def test_bmr_male_vs_female(self):
        """相同身体数据下，男性 BMR 应高于女性（男性 +5，女性 -161）"""
        args = dict(weight=70, height=170, age=30)
        male_bmr = calculate_bmr(**args, gender="male")
        female_bmr = calculate_bmr(**args, gender="female")
        assert male_bmr > female_bmr


class TestCalculateDailyTarget:
    """每日热量目标计算测试"""

    def test_maintain_target(self):
        """维持体重：目标 = BMR × 活动系数"""
        target = calculate_daily_calorie_target(bmr=1700, activity_level=1.55, goal="maintain")
        assert target == int(1700 * 1.55)

    def test_lose_target(self):
        """减脂：目标 = BMR × 活动系数 - 500"""
        target = calculate_daily_calorie_target(bmr=1700, activity_level=1.55, goal="lose")
        assert target == int(1700 * 1.55 - 500)

    def test_gain_target(self):
        """增肌：目标 = BMR × 活动系数 + 300"""
        target = calculate_daily_calorie_target(bmr=1700, activity_level=1.55, goal="gain")
        assert target == int(1700 * 1.55 + 300)

    def test_minimum_target(self):
        """热量目标不应低于 1200 kcal（保证基本营养）"""
        target = calculate_daily_calorie_target(bmr=1000, activity_level=1.2, goal="lose")
        assert target >= 1200

    def test_target_integer(self):
        """返回的热量目标应为整数"""
        target = calculate_daily_calorie_target(bmr=1680.5, activity_level=1.375, goal="maintain")
        assert isinstance(target, int)


class TestCalculateExerciseCalories:
    """运动消耗热量计算测试"""

    def test_running_30min(self):
        """跑步(8km/h) 30分钟，70kg 男性"""
        # MET=8.0, 70kg, 30min = 8.0 * 70 * 0.5 = 280 kcal
        calories = calculate_exercise_calories(met=8.0, weight=70, duration=30)
        assert calories == pytest.approx(280, 0.5)

    def test_swimming_45min(self):
        """游泳(自由泳) 45分钟，65kg"""
        # MET=8.3, 65kg, 45min = 8.3 * 65 * 0.75 = 404.6 kcal
        calories = calculate_exercise_calories(met=8.3, weight=65, duration=45)
        assert calories == pytest.approx(404.6, 0.5)

    def test_walking_60min(self):
        """散步(3km/h) 60分钟，80kg"""
        # MET=2.5, 80kg, 60min = 2.5 * 80 * 1.0 = 200 kcal
        calories = calculate_exercise_calories(met=2.5, weight=80, duration=60)
        assert calories == pytest.approx(200, 0.5)

    def test_zero_duration(self):
        """时长为0时消耗应为0"""
        calories = calculate_exercise_calories(met=8.0, weight=70, duration=0)
        assert calories == 0.0

    def test_positive_result(self):
        """正常输入应返回正数"""
        calories = calculate_exercise_calories(met=5, weight=60, duration=10)
        assert calories > 0

    def test_heavy_person_burns_more(self):
        """体重越重消耗越多"""
        light = calculate_exercise_calories(met=8.0, weight=50, duration=30)
        heavy = calculate_exercise_calories(met=8.0, weight=100, duration=30)
        assert heavy > light


class TestCalculateMacroTargets:
    """营养素目标分配测试"""

    def test_lose_macros(self):
        """减脂：蛋白质 35% 脂肪 25% 碳水 40%"""
        macros = calculate_macro_targets(daily_calories=2000, goal="lose")
        assert macros["protein"] == pytest.approx(2000 * 0.35 / 4, 0.5)
        assert macros["fat"] == pytest.approx(2000 * 0.25 / 9, 0.5)
        assert macros["carbs"] == pytest.approx(2000 * 0.40 / 4, 0.5)

    def test_gain_macros(self):
        """增肌：蛋白质 30% 脂肪 20% 碳水 50%"""
        macros = calculate_macro_targets(daily_calories=2500, goal="gain")
        assert macros["protein"] == pytest.approx(2500 * 0.30 / 4, 0.5)
        assert macros["fat"] == pytest.approx(2500 * 0.20 / 9, 0.5)
        assert macros["carbs"] == pytest.approx(2500 * 0.50 / 4, 0.5)

    def test_maintain_macros(self):
        """维持：蛋白质 25% 脂肪 30% 碳水 45%"""
        macros = calculate_macro_targets(daily_calories=1800, goal="maintain")
        assert macros["protein"] == pytest.approx(1800 * 0.25 / 4, 0.5)
        assert macros["fat"] == pytest.approx(1800 * 0.30 / 9, 0.5)
        assert macros["carbs"] == pytest.approx(1800 * 0.45 / 4, 0.5)

    def test_returns_dict_with_keys(self):
        """返回值为包含三个键的字典"""
        macros = calculate_macro_targets(2000, "maintain")
        assert set(macros.keys()) == {"protein", "fat", "carbs"}

    def test_calorie_sum_approximation(self):
        """三大营养素的总热量应接近目标热量"""
        macros = calculate_macro_targets(2000, "maintain")
        total_calories = macros["protein"] * 4 + macros["fat"] * 9 + macros["carbs"] * 4
        assert abs(total_calories - 2000) < 50  # 允许一定误差（四舍五入）
