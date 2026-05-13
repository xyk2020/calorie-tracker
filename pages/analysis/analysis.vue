<!-- ========================================
  analysis.vue - 数据分析页

  展示用户的周报、体重趋势和运动分析。
  数据来自后端的 /api/analysis 和 /api/weight/records 接口。
  ======================================== -->
<template>
  <view class="analysis-page">
    <!-- ===== 时间段选择 ===== -->
    <view class="period-tabs">
      <view
        v-for="p in periods"
        :key="p.value"
        class="period-tab"
        :class="{ active: activePeriod === p.value }"
        @click="activePeriod = p.value; loadData()"
      >
        {{ p.label }}
      </view>
    </view>

    <!-- ===== 热量趋势 ===== -->
    <view class="card">
      <text class="card-title">热量趋势</text>
      <view class="trend-row">
        <view class="trend-item">
          <text class="trend-value green">{{ report.avgCaloriesIn }}</text>
          <text class="trend-label">日均摄入(kcal)</text>
        </view>
        <view class="trend-item">
          <text class="trend-value orange">{{ report.avgCaloriesOut }}</text>
          <text class="trend-label">日均消耗(kcal)</text>
        </view>
        <view class="trend-item">
          <text class="trend-value" :class="report.avgNetCalories > 0 ? 'red' : 'green'">
            {{ report.avgNetCalories }}
          </text>
          <text class="trend-label">日均净热量</text>
        </view>
      </view>
    </view>

    <!-- ===== 营养素分析 ===== -->
    <view class="card">
      <text class="card-title">营养素</text>
      <view class="trend-row">
        <view class="trend-item">
          <text class="trend-value">{{ report.avgProtein }}g</text>
          <text class="trend-label">日均蛋白质</text>
        </view>
        <view class="trend-item">
          <text class="trend-value">{{ report.avgFat }}g</text>
          <text class="trend-label">日均脂肪</text>
        </view>
        <view class="trend-item">
          <text class="trend-value">{{ report.avgCarbs }}g</text>
          <text class="trend-label">日均碳水</text>
        </view>
      </view>
    </view>

    <!-- ===== 运动统计 ===== -->
    <view class="card">
      <text class="card-title">运动统计</text>
      <view class="trend-row">
        <view class="trend-item">
          <text class="trend-value">{{ report.totalExerciseMinutes || 0 }}</text>
          <text class="trend-label">总时长(分钟)</text>
        </view>
      </view>
    </view>

    <!-- ===== 体重变化 ===== -->
    <view class="card" v-if="weightTrend.records && weightTrend.records.length > 0">
      <text class="card-title">体重变化</text>
      <view class="trend-row">
        <view class="trend-item">
          <text class="trend-value">{{ weightTrend.minWeight }}kg</text>
          <text class="trend-label">最低</text>
        </view>
        <view class="trend-item">
          <text class="trend-value">{{ weightTrend.maxWeight }}kg</text>
          <text class="trend-label">最高</text>
        </view>
        <view class="trend-item">
          <text class="trend-value" :class="weightTrend.totalChange < 0 ? 'green' : 'orange'">
            {{ weightTrend.totalChange > 0 ? '+' : '' }}{{ weightTrend.totalChange }}kg
          </text>
          <text class="trend-label">总变化</text>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { get } from '@/utils/request.js'
import dayjs from 'dayjs'

const periods = [
  { label: '本周', value: 'week' },
  { label: '本月', value: 'month' },
]
const activePeriod = ref('week')

const report = ref({
  avgCaloriesIn: 0,
  avgCaloriesOut: 0,
  avgNetCalories: 0,
  avgProtein: 0,
  avgFat: 0,
  avgCarbs: 0,
  totalExerciseMinutes: 0,
})

const weightTrend = ref({ records: [], minWeight: 0, maxWeight: 0, totalChange: 0 })

// 计算周起始日期（本周一）
const weekStart = computed(() => {
  const today = dayjs()
  return today.subtract(today.day() === 0 ? 6 : today.day() - 1, 'day').format('YYYY-MM-DD')
})

async function loadData() {
  try {
    // 加载周报或月报
    if (activePeriod.value === 'week') {
      const data = await get('/api/analysis/weekly', { week_start: weekStart.value })
      report.value = data
    }

    // 加载体重趋势（最近 30 天）
    const weightData = await get('/api/analysis/trend', { days: 30 })
    weightTrend.value = weightData
  } catch (e) {
    console.error('加载分析数据失败:', e)
  }
}

onShow(() => { loadData() })
</script>

<style lang="scss" scoped>
/* ===== 时间段 Tab ===== */
.period-tabs {
  display: flex; margin: 16rpx 24rpx;
  background: #fff; border-radius: 12rpx; overflow: hidden;
}
.period-tab {
  flex: 1; text-align: center; padding: 20rpx 0;
  font-size: 28rpx; color: $text-secondary;
}
.period-tab.active { background: $primary-color; color: #fff; }

/* ===== 卡片 ===== */
.card-title { font-size: 30rpx; font-weight: bold; margin-bottom: 16rpx; display: block; }
.trend-row { display: flex; justify-content: space-around; }
.trend-item { text-align: center; }
.trend-value { font-size: 32rpx; font-weight: bold; display: block; }
.trend-value.green { color: $primary-color; }
.trend-value.orange { color: $warning-color; }
.trend-value.red { color: $danger-color; }
.trend-label { font-size: 22rpx; color: $text-hint; }
</style>
