<!-- ========================================
  exercise.vue - 运动记录页

  展示今日运动记录列表，支持：
  - 日期切换查看历史记录
  - 运动时长和消耗热量汇总
  - 跳转到运动搜索页添加新记录
  ======================================== -->
<template>
  <view class="exercise-page">
    <!-- ===== 日期选择器 ===== -->
    <view class="date-bar">
      <view class="date-arrow" @click="changeDate(-1)">‹</view>
      <text class="date-text">{{ displayDate }}</text>
      <view class="date-arrow" @click="changeDate(1)">›</view>
    </view>

    <!-- ===== 运动汇总 ===== -->
    <view class="summary-card">
      <view class="summary-item">
        <text class="sum-num orange">{{ summary.totalCalories }}</text>
        <text class="sum-label">消耗(kcal)</text>
      </view>
      <view class="summary-item">
        <text class="sum-num">{{ summary.totalDuration }}</text>
        <text class="sum-label">运动时长(分钟)</text>
      </view>
      <view class="summary-item">
        <text class="sum-num">{{ summary.totalCount }}</text>
        <text class="sum-label">运动次数</text>
      </view>
    </view>

    <!-- ===== 运动记录列表 ===== -->
    <view class="record-list" v-if="records.length > 0">
      <view
        v-for="record in records"
        :key="record.id"
        class="record-item"
        @longpress="deleteRecord(record.id)"
      >
        <view class="record-left">
          <view class="record-icon">{{ getIcon(record.exerciseName) }}</view>
          <view class="record-info">
            <text class="record-name">{{ record.exerciseName }}</text>
            <text class="record-duration">{{ record.duration }} 分钟 · MET {{ record.met }}</text>
          </view>
        </view>
        <text class="record-calories">{{ record.calories }} kcal</text>
      </view>
    </view>

    <!-- 空状态 -->
    <view class="empty" v-else>
      <text class="empty-text">还没有运动记录</text>
      <text class="empty-hint">点击下方按钮开始记录</text>
    </view>

    <!-- ===== 添加按钮 ===== -->
    <view class="add-btn" @click="goToSearch">
      <text class="add-icon">+</text>
      <text class="add-label">添加运动</text>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import { onShow, onLoad } from '@dcloudio/uni-app'
import { get, del } from '@/utils/request.js'
import dayjs from 'dayjs'

const selectedDate = ref(dayjs().format('YYYY-MM-DD'))
const displayDate = computed(() => {
  const d = dayjs(selectedDate.value)
  const today = dayjs().format('YYYY-MM-DD')
  if (selectedDate.value === today) return '今天'
  const yesterday = dayjs().subtract(1, 'day').format('YYYY-MM-DD')
  if (selectedDate.value === yesterday) return '昨天'
  return d.format('M月D日')
})

const records = ref([])
const summary = ref({ totalCalories: 0, totalDuration: 0, totalCount: 0 })

async function loadRecords() {
  try {
    const data = await get('/api/exercise/records', { record_date: selectedDate.value })
    records.value = data.items || []
    summary.value = {
      totalCalories: data.totalCalories || 0,
      totalDuration: data.totalDuration || 0,
      totalCount: data.totalCount || 0,
    }
  } catch (e) {
    console.error('加载运动记录失败:', e)
  }
}

function changeDate(delta) {
  selectedDate.value = dayjs(selectedDate.value).add(delta, 'day').format('YYYY-MM-DD')
  loadRecords()
}

function deleteRecord(id) {
  uni.showModal({
    title: '删除记录',
    content: '确定删除这条运动记录吗？',
    success: async (res) => {
      if (res.confirm) {
        await del(`/api/exercise/records/${id}`)
        await loadRecords()
        uni.showToast({ title: '已删除', icon: 'success' })
      }
    },
  })
}

// 根据运动名称返回图标
function getIcon(name) {
  if (name.includes('跑步')) return '🏃'
  if (name.includes('游泳')) return '🏊'
  if (name.includes('骑行')) return '🚴'
  if (name.includes('力量') || name.includes('深蹲') || name.includes('硬拉') || name.includes('哑铃')) return '🏋️'
  if (name.includes('瑜伽') || name.includes('普拉提')) return '🧘'
  if (name.includes('跳绳')) return '⏭️'
  if (name.includes('篮球')) return '🏀'
  if (name.includes('足球')) return '⚽'
  if (name.includes('羽毛球')) return '🏸'
  return '💪'
}

function goToSearch() {
  uni.navigateTo({
    url: `/pages/exercise-search/exercise-search?date=${selectedDate.value}`
  })
}

onLoad(() => { loadRecords() })
onShow(() => { loadRecords() })
</script>

<style lang="scss" scoped>
.exercise-page { padding-bottom: 32rpx; }

/* ===== 日期栏 ===== */
.date-bar {
  display: flex; align-items: center; justify-content: center;
  padding: 16rpx 0; background: #fff;
}
.date-arrow { font-size: 48rpx; color: $primary-color; padding: 0 32rpx; }
.date-text { font-size: 32rpx; font-weight: bold; min-width: 160rpx; text-align: center; }

/* ===== 汇总卡片 ===== */
.summary-card {
  display: flex; justify-content: space-around;
  margin: 16rpx 24rpx; padding: 24rpx;
  background: #fff; border-radius: 16rpx; box-shadow: $shadow-card;
}
.summary-item { text-align: center; }
.sum-num { font-size: 36rpx; font-weight: bold; color: $primary-color; display: block; }
.sum-num.orange { color: $warning-color; }
.sum-label { font-size: 22rpx; color: $text-hint; }

/* ===== 记录列表 ===== */
.record-list { padding: 0 24rpx; }
.record-item {
  display: flex; align-items: center; justify-content: space-between;
  padding: 24rpx; margin-bottom: 12rpx;
  background: #fff; border-radius: 12rpx; box-shadow: $shadow-card;
}
.record-left { display: flex; align-items: center; flex: 1; }
.record-icon { font-size: 48rpx; margin-right: 16rpx; }
.record-name { font-size: 30rpx; font-weight: 500; display: block; }
.record-duration { font-size: 24rpx; color: $text-hint; margin-top: 4rpx; }
.record-calories { font-size: 30rpx; font-weight: bold; color: $warning-color; }

/* ===== 空状态 ===== */
.empty { display: flex; flex-direction: column; align-items: center; padding: 100rpx 0; }
.empty-text { font-size: 30rpx; color: $text-hint; }
.empty-hint { font-size: 24rpx; color: $text-hint; margin-top: 8rpx; }

/* ===== 添加按钮 ===== */
.add-btn {
  position: fixed; bottom: 120rpx; right: 40rpx;
  width: 120rpx; height: 120rpx;
  background: linear-gradient(135deg, $warning-color, #F57C00);
  border-radius: 50%; display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  box-shadow: 0 8rpx 24rpx rgba(255, 152, 0, 0.4);
}
.add-icon { font-size: 48rpx; color: #fff; font-weight: bold; }
.add-label { font-size: 20rpx; color: #fff; }
</style>
