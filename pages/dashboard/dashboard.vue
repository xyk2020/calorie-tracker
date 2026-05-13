<!-- ========================================
  dashboard.vue - 首页仪表盘 (Apple 风格)

  展示热量环形图、营养素进度、饮水追踪、今日运动概要。
  ======================================== -->
<template>
  <view class="page">
    <!-- 热量环形图卡片 -->
    <view class="card hero-card">
      <view class="ring-wrap">
        <view class="ring-label">
          <text class="ring-num">{{ Math.round(userStore.dailySummary.caloriesIn) }}</text>
          <text class="ring-total">/ {{ userStore.profile.dailyCalorieTarget }} kcal</text>
        </view>
        <view class="ring-bar-bg">
          <view class="ring-bar-fill"
            :style="{ width: calPct + '%', background: calColor }"></view>
        </view>
        <text class="ring-status" :style="{ color: calColor }">{{ calStatus }}</text>
      </view>

      <view class="stat-row">
        <view class="stat-item">
          <text class="stat-val orange">{{ Math.round(userStore.dailySummary.caloriesOut) }}</text>
          <text class="stat-lbl">运动消耗</text>
        </view>
        <view class="stat-item">
          <text class="stat-val" :class="remainCal < 0 ? 'red' : remainCal < 200 ? 'orange' : 'green'">
            {{ userStore.remainingCalories }}
          </text>
          <text class="stat-lbl">剩余预算</text>
        </view>
        <view class="stat-item">
          <text class="stat-val">{{ Math.round(userStore.dailySummary.bmr) }}</text>
          <text class="stat-lbl">基础代谢</text>
        </view>
      </view>
    </view>

    <!-- 营养素进度 -->
    <view class="card" v-if="userStore.profile.proteinTarget > 0">
      <text class="card-title">每日营养素</text>
      <view v-for="m in macros" :key="m.name" class="macro-row">
        <view class="macro-hd">
          <text class="macro-name">{{ m.name }}</text>
          <text class="macro-val">{{ Math.round(m.current) }}<text class="hint"> / {{ Math.round(m.target) }}g</text></text>
        </view>
        <view class="bar"><view class="bar-fill" :style="{ width: m.pct + '%', background: m.color }"></view></view>
      </view>
    </view>

    <!-- 饮水 -->
    <view class="card">
      <text class="card-title">💧 饮水量</text>
      <view class="water-row">
        <view v-for="i in 8" :key="i" class="water-dot"
          :class="{ filled: i <= waterCount }"
          @click="waterCount = i === waterCount ? i - 1 : i">
          <text v-if="i <= waterCount">💧</text>
        </view>
      </view>
      <text class="hint-text mt8">{{ waterCount }}/8 杯 (约 {{ waterCount * 250 }}ml)</text>
    </view>

    <!-- 今日运动 -->
    <view class="card" v-if="userStore.dailySummary.exerciseCount > 0">
      <text class="card-title">今日运动</text>
      <view class="stat-row">
        <view class="stat-item">
          <text class="stat-val orange">{{ userStore.dailySummary.exerciseMinutes }}</text>
          <text class="stat-lbl">分钟</text>
        </view>
        <view class="stat-item">
          <text class="stat-val">{{ userStore.dailySummary.exerciseCount }}</text>
          <text class="stat-lbl">次数</text>
        </view>
        <view class="stat-item">
          <text class="stat-val" :class="userStore.dailySummary.netCalories < 0 ? 'green' : 'red'">
            {{ Math.round(userStore.dailySummary.netCalories) }}
          </text>
          <text class="stat-lbl">净热量差</text>
        </view>
      </view>
    </view>

    <!-- 快捷入口 -->
    <view class="quick-row">
      <view class="quick-btn green" @click="goTo('/pages/diet/diet', true)">
        <text class="quick-icon">🍽️</text>
        <text class="quick-label">记饮食</text>
      </view>
      <view class="quick-btn orange" @click="goTo('/pages/exercise/exercise', true)">
        <text class="quick-icon">🏃</text>
        <text class="quick-label">记运动</text>
      </view>
      <view class="quick-btn blue" @click="goTo('/pages/weight-log/weight-log')">
        <text class="quick-icon">⚖️</text>
        <text class="quick-label">记体重</text>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { useUserStore } from '@/stores/user.js'

const userStore = useUserStore()
const waterCount = ref(0)

const remainCal = computed(() => Math.round((userStore.profile.dailyCalorieTarget - userStore.dailySummary.caloriesIn) * 10) / 10)
const calPct = computed(() => Math.min(100, Math.round(userStore.dailySummary.caloriesIn / userStore.profile.dailyCalorieTarget * 100)))
const calColor = computed(() => calPct.value >= 100 ? '#FF3B30' : calPct.value >= 80 ? '#FF9500' : '#34C759')
const calStatus = computed(() => calPct.value >= 100 ? '已超预算' : calPct.value >= 80 ? '接近上限' : remainCal.value + ' kcal 剩余')

const macros = computed(() => [
  { name: '蛋白质', current: userStore.dailySummary.proteinTotal, target: userStore.profile.proteinTarget, pct: userStore.profile.proteinTarget > 0 ? Math.min(100, userStore.dailySummary.proteinTotal / userStore.profile.proteinTarget * 100) : 0, color: '#FF9500' },
  { name: '脂肪', current: userStore.dailySummary.fatTotal, target: userStore.profile.fatTarget, pct: userStore.profile.fatTarget > 0 ? Math.min(100, userStore.dailySummary.fatTotal / userStore.profile.fatTarget * 100) : 0, color: '#FFCC00' },
  { name: '碳水', current: userStore.dailySummary.carbsTotal, target: userStore.profile.carbsTarget, pct: userStore.profile.carbsTarget > 0 ? Math.min(100, userStore.dailySummary.carbsTotal / userStore.profile.carbsTarget * 100) : 0, color: '#007AFF' },
])

onShow(async () => {
  try {
    if (!userStore.isLoggedIn) await userStore.login()
    await userStore.fetchDailySummary()
  } catch (e) { console.error('加载失败:', e) }
})

function goTo(url, isTab = false) {
  if (isTab) uni.switchTab({ url })
  else uni.navigateTo({ url })
}
</script>

<style lang="scss" scoped>
.page { padding: 16rpx 24rpx 40rpx; }
.card { background: #fff; border-radius: 24rpx; padding: 28rpx; margin-bottom: 20rpx; box-shadow: 0 2rpx 12rpx rgba(0,0,0,0.04); }
.card-title { font-size: 30rpx; font-weight: 700; margin-bottom: 20rpx; display:block; }

/* Hero Card */
.hero-card {
  background: linear-gradient(135deg, #34C759, #30D158);
  color: #fff; text-align: center;
}
.ring-wrap { padding: 10rpx 0 20rpx; }
.ring-num { font-size: 80rpx; font-weight: 800; }
.ring-total { font-size: 26rpx; opacity: 0.8; display:block; }
.ring-bar-bg { height: 16rpx; background: rgba(255,255,255,0.25); border-radius: 8rpx; overflow:hidden; margin: 16rpx 0 8rpx; }
.ring-bar-fill { height: 100%; border-radius: 8rpx; transition: width 0.4s ease; }
.ring-status { font-size: 24rpx; }

/* Stats */
.stat-row { display:flex; justify-content:space-around; margin-top:16rpx; }
.stat-item { text-align:center; }
.stat-val { font-size: 40rpx; font-weight: 700; display:block; }
.stat-val.orange { color: #FF9500; } .stat-val.red { color: #FF3B30; } .stat-val.green { color: #34C759; }
.stat-lbl { font-size: 22rpx; opacity: 0.7; }

.hero-card .stat-row { border-top: 1rpx solid rgba(255,255,255,0.15); padding-top: 20rpx; }
.hero-card .stat-val { font-size: 36rpx; color: rgba(255,255,255,0.9); }
.hero-card .stat-lbl { color: rgba(255,255,255,0.7); }

/* Macro bars */
.macro-row { margin-bottom: 16rpx; }
.macro-hd { display:flex; justify-content:space-between; margin-bottom:8rpx; }
.macro-name { font-size: 26rpx; color: #666; }
.macro-val { font-size: 26rpx; font-weight:600; }
.hint { font-weight:400; color:#999; font-size:24rpx; }
.bar { height:10rpx; background:rgba(120,120,128,0.15); border-radius:5rpx; overflow:hidden; }
.bar-fill { height:100%; border-radius:5rpx; transition:width 0.4s ease; }

/* Water */
.water-row { display:flex; gap:10rpx; flex-wrap:wrap; }
.water-dot {
  width:60rpx; height:60rpx; border-radius:50%; border:3rpx solid #E5E5EA;
  display:flex; align-items:center; justify-content:center; font-size:24rpx;
  transition:all 0.2s;
}
.water-dot.filled { border-color:#5AC8FA; background:rgba(90,200,250,0.1); }
.mt8 { margin-top:16rpx; }
.hint-text { font-size:24rpx; color:#999; }

/* Quick actions */
.quick-row { display:flex; gap:16rpx; margin-top:8rpx; }
.quick-btn {
  flex:1; display:flex; flex-direction:column; align-items:center;
  padding:28rpx 0; border-radius:20rpx;
  box-shadow:0 2rpx 12rpx rgba(0,0,0,0.06);
}
.quick-btn.green { background:#34C759; }
.quick-btn.orange { background:#FF9500; }
.quick-btn.blue { background:#007AFF; }
.quick-icon { font-size:44rpx; }
.quick-label { font-size:24rpx; color:#fff; margin-top:8rpx; font-weight:600; }
</style>
