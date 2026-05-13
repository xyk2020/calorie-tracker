// ========================================
// userStore.js - 用户状态管理 (Pinia)
//
// 管理用户登录状态、个人资料和热量预算。
// 全局共享的响应式数据，所有页面都可读取。
// ========================================
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { get, post, put } from '@/utils/request.js'

export const useUserStore = defineStore('user', () => {
  // ===== 状态 =====

  /** 是否已登录 */
  const isLoggedIn = ref(false)

  /** 用户个人资料 */
  const profile = ref({
    id: 0,
    nickname: '',
    avatarUrl: '',
    gender: 'male',
    age: 25,
    height: 170,
    currentWeight: 70,
    targetWeight: 65,
    goal: 'lose',
    activityLevel: 1.55,
    dailyCalorieTarget: 2000,
    proteinTarget: 0,
    fatTarget: 0,
    carbsTarget: 0,
  })

  /** 今日热量汇总 */
  const dailySummary = ref({
    date: '',
    calorieTarget: 2000,
    caloriesIn: 0,
    caloriesOut: 0,
    bmr: 0,
    netCalories: 0,
    proteinTotal: 0,
    fatTotal: 0,
    carbsTotal: 0,
    proteinTarget: 0,
    fatTarget: 0,
    carbsTarget: 0,
    exerciseMinutes: 0,
    exerciseCount: 0,
  })

  // ===== 计算属性 =====

  /** 剩余热量预算 */
  const remainingCalories = computed(() =>
    Math.round((profile.value.dailyCalorieTarget - dailySummary.value.caloriesIn) * 10) / 10
  )

  /** 预算消耗百分比 */
  const calorieProgress = computed(() => {
    if (profile.value.dailyCalorieTarget <= 0) return 0
    return Math.min(100, Math.round(dailySummary.value.caloriesIn / profile.value.dailyCalorieTarget * 100))
  })

  // ===== 方法 =====

  /**
   * 微信小程序登录
   * 1. 调用 wx.login() 获取临时 code
   * 2. 发送 code 到后端换取 JWT Token
   * 3. 保存 Token 并加载用户资料
   */
  async function login() {
    return new Promise(async (resolve, reject) => {
      uni.login({
        async success(res) {
          if (!res.code) {
            reject(new Error('wx.login 失败'))
            return
          }
          try {
            // 发送 code 到后端
            const data = await post('/api/auth/login', { code: res.code })
            // 保存 Token
            uni.setStorageSync('access_token', data.access_token)
            profile.value.id = data.user_id
            isLoggedIn.value = true
            // 加载用户资料和今日汇总
            await Promise.all([fetchProfile(), fetchDailySummary()])
            resolve(data)
          } catch (err) {
            reject(err)
          }
        },
        fail(err) {
          reject(err)
        },
      })
    })
  }

  /**
   * 获取用户个人资料
   */
  async function fetchProfile() {
    const data = await get('/api/user/profile')
    profile.value = { ...profile.value, ...data }
  }

  /**
   * 更新用户个人资料
   */
  async function updateProfile(updateData) {
    const data = await put('/api/user/profile', updateData)
    profile.value = { ...profile.value, ...data }
  }

  /**
   * 获取今日热量汇总
   */
  async function fetchDailySummary() {
    const data = await get('/api/user/daily-summary')
    dailySummary.value = data
  }

  return {
    isLoggedIn,
    profile,
    dailySummary,
    remainingCalories,
    calorieProgress,
    login,
    fetchProfile,
    updateProfile,
    fetchDailySummary,
  }
})
