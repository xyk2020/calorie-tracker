// ========================================
// calorie.js - 热量计算工具函数
//
// 前端侧的热量计算，可与后端计算结果互相校验。
// 前端实时计算可减少服务器往返，提升用户体验。
// ========================================

/**
 * 计算基础代谢率 (BMR)
 * 使用 Mifflin-St Jeor 公式
 *
 * @param {number} weight - 体重(kg)
 * @param {number} height - 身高(cm)
 * @param {number} age - 年龄
 * @param {string} gender - 性别 'male' / 'female'
 * @returns {number} 基础代谢率(kcal/天)
 */
export function calcBMR(weight, height, age, gender) {
  let bmr = 10 * weight + 6.25 * height - 5 * age
  if (gender === 'male') {
    bmr += 5
  } else {
    bmr -= 161
  }
  return Math.round(bmr * 10) / 10
}

/**
 * 计算每日热量预算
 *
 * @param {number} bmr - 基础代谢率
 * @param {number} activityLevel - 活动系数 (1.2~1.9)
 * @param {string} goal - 目标 'lose' / 'gain' / 'maintain'
 * @returns {number} 每日推荐摄入热量(kcal)
 */
export function calcDailyTarget(bmr, activityLevel, goal) {
  const tdee = bmr * activityLevel
  if (goal === 'lose') return Math.max(1200, Math.round(tdee - 500))
  if (goal === 'gain') return Math.round(tdee + 300)
  return Math.round(tdee)
}

/**
 * 计算运动消耗热量
 *
 * @param {number} met - 运动 MET 值
 * @param {number} weight - 体重(kg)
 * @param {number} durationMin - 运动时长(分钟)
 * @returns {number} 消耗热量(kcal)
 */
export function calcExerciseCalories(met, weight, durationMin) {
  const hours = durationMin / 60
  return Math.round(met * weight * hours * 10) / 10
}

/**
 * 三大营养素推荐分配
 *
 * @param {number} dailyCalories - 每日热量目标(kcal)
 * @param {string} goal - 目标
 * @returns {{ protein: number, fat: number, carbs: number }} 营养素克数
 */
export function calcMacroTargets(dailyCalories, goal) {
  let proteinPct, fatPct, carbsPct
  if (goal === 'lose') {
    proteinPct = 0.35; fatPct = 0.25; carbsPct = 0.40
  } else if (goal === 'gain') {
    proteinPct = 0.30; fatPct = 0.20; carbsPct = 0.50
  } else {
    proteinPct = 0.25; fatPct = 0.30; carbsPct = 0.45
  }
  return {
    protein: Math.round(dailyCalories * proteinPct / 4 * 10) / 10,
    fat: Math.round(dailyCalories * fatPct / 9 * 10) / 10,
    carbs: Math.round(dailyCalories * carbsPct / 4 * 10) / 10,
  }
}
