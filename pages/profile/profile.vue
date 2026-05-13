<!-- ========================================
  profile.vue - 我的 (Apple 风格)

  用户数据概览 + 功能菜单
  ======================================== -->
<template>
  <view class="page">
    <!-- 用户头部 -->
    <view class="user-header">
      <view class="avatar">😊</view>
      <text class="nickname">测试用户</text>
      <text class="goal-tag">{{ goalLabel }}</text>
    </view>

    <!-- 身体数据 -->
    <view class="card">
      <text class="card-title">身体数据</text>
      <view class="stat-row">
        <view class="stat-item">
          <text class="stat-val">{{ userStore.profile.currentWeight }}</text>
          <text class="stat-lbl">体重 kg</text>
        </view>
        <view class="stat-item">
          <text class="stat-val">{{ userStore.profile.targetWeight }}</text>
          <text class="stat-lbl">目标 kg</text>
        </view>
        <view class="stat-item">
          <text class="stat-val">{{ userStore.profile.height }}</text>
          <text class="stat-lbl">身高 cm</text>
        </view>
      </view>
    </view>

    <!-- 热量预算 -->
    <view class="card">
      <text class="card-title">热量预算</text>
      <view class="budget-row">
        <view class="budget-item">
          <text class="budget-num green">{{ userStore.profile.dailyCalorieTarget }}</text>
          <text class="budget-lbl">每日目标 kcal</text>
        </view>
        <view class="budget-item">
          <text class="budget-num">P{{ userStore.profile.proteinTarget || 0 }}g</text>
          <text class="budget-lbl">F{{ userStore.profile.fatTarget || 0 }}g</text>
          <text class="budget-lbl">C{{ userStore.profile.carbsTarget || 0 }}g</text>
        </view>
      </view>
    </view>

    <!-- 菜单 -->
    <view class="menu-card">
      <view class="menu-item" @click="goTo('/pages/weight-log/weight-log')">
        <text class="menu-icon">⚖️</text>
        <text class="menu-text">体重记录</text>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="goTo('/pages/analysis/analysis')">
        <text class="menu-icon">📊</text>
        <text class="menu-text">数据分析</text>
        <text class="menu-arrow">›</text>
      </view>
      <view class="menu-item" @click="goTo('/pages/settings/settings')">
        <text class="menu-icon">⚙️</text>
        <text class="menu-text">设置</text>
        <text class="menu-arrow">›</text>
      </view>
    </view>
  </view>
</template>

<script setup>
import { computed } from 'vue'
import { useUserStore } from '@/stores/user.js'
const userStore = useUserStore()
const goalLabel = computed(() => ({lose:'🎯 减脂中',gain:'💪 增肌中',maintain:'⚖️ 维持中'}[userStore.profile.goal]||''))
function goTo(url) { uni.navigateTo({ url }) }
</script>

<style lang="scss" scoped>
.page { padding:0 24rpx 40rpx; }
.user-header {
  display:flex; flex-direction:column; align-items:center; padding:40rpx 0 32rpx;
}
.avatar { width:120rpx; height:120rpx; border-radius:50%; background:linear-gradient(135deg,#34C759,#5AC8FA); display:flex; align-items:center; justify-content:center; font-size:52rpx; }
.nickname { font-size:34rpx; font-weight:700; margin-top:16rpx; }
.goal-tag { font-size:24rpx; color:#999; margin-top:6rpx; }
.card { background:#fff; border-radius:20rpx; padding:24rpx; margin-bottom:16rpx; box-shadow:0 1rpx 4rpx rgba(0,0,0,0.04); }
.card-title { font-size:28rpx; font-weight:700; margin-bottom:16rpx; display:block; }
.stat-row { display:flex; justify-content:space-around; }
.stat-item { text-align:center; }
.stat-val { font-size:38rpx; font-weight:700; display:block; }
.stat-lbl { font-size:22rpx; color:#999; }
.budget-row { display:flex; justify-content:space-around; text-align:center; }
.budget-num { font-size:38rpx; font-weight:700; display:block; }
.budget-num.green { color:#34C759; }
.budget-lbl { font-size:22rpx; color:#999; }
.menu-card { background:#fff; border-radius:20rpx; overflow:hidden; box-shadow:0 1rpx 4rpx rgba(0,0,0,0.04); }
.menu-item { display:flex; align-items:center; padding:28rpx 24rpx; border-bottom:1rpx solid #F2F2F7; gap:12rpx; }
.menu-item:last-child { border-bottom:none; }
.menu-icon { font-size:36rpx; }
.menu-text { flex:1; font-size:30rpx; }
.menu-arrow { font-size:32rpx; color:#C7C7CC; }
</style>
