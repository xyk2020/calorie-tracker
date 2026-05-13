<!-- ========================================
  diet.vue - 饮食记录页

  展示今日饮食记录列表，支持：
  - 按餐别筛选（早/午/晚/加餐）
  - 查看每餐总热量
  - 跳转到食物搜索页添加新记录
  - 滑动删除记录
  ======================================== -->
<template>
  <view class="diet-page">
    <!-- ===== 日期选择器 ===== -->
    <view class="date-bar">
      <view class="date-arrow" @click="changeDate(-1)">‹</view>
      <text class="date-text" @click="showDatePicker">{{ displayDate }}</text>
      <view class="date-arrow" @click="changeDate(1)">›</view>
    </view>

    <!-- ===== 饮食汇总 ===== -->
    <view class="summary-card">
      <view class="summary-item">
        <text class="sum-num">{{ summary.totalCalories }}</text>
        <text class="sum-label">总热量(kcal)</text>
      </view>
      <view class="summary-item">
        <text class="sum-num">{{ summary.totalProtein }}g</text>
        <text class="sum-label">蛋白质</text>
      </view>
      <view class="summary-item">
        <text class="sum-num">{{ summary.totalFat }}g</text>
        <text class="sum-label">脂肪</text>
      </view>
      <view class="summary-item">
        <text class="sum-num">{{ summary.totalCarbs }}g</text>
        <text class="sum-label">碳水</text>
      </view>
    </view>

    <!-- ===== 餐别筛选 ===== -->
    <view class="meal-tabs">
      <view
        v-for="tab in mealTabs"
        :key="tab.value"
        class="meal-tab"
        :class="{ active: activeMeal === tab.value }"
        @click="activeMeal = tab.value"
      >
        {{ tab.label }}
      </view>
    </view>

    <!-- ===== 饮食记录列表 ===== -->
    <view class="record-list" v-if="filteredRecords.length > 0">
      <view
        v-for="record in filteredRecords"
        :key="record.id"
        class="record-item"
        @longpress="deleteRecord(record.id)"
      >
        <view class="record-info">
          <text class="record-name">{{ record.foodName }}</text>
          <text class="record-amount">{{ record.amount }}{{ record.unit }}</text>
        </view>
        <view class="record-calories">
          <text class="cal-value">{{ record.calories }} kcal</text>
          <text class="cal-macro">
            P{{ record.protein }}g F{{ record.fat }}g C{{ record.carbs }}g
          </text>
        </view>
      </view>
    </view>

    <!-- 空状态 -->
    <view class="empty" v-else>
      <text class="empty-text">还没有饮食记录</text>
      <text class="empty-hint">点击下方按钮开始记录</text>
    </view>

    <!-- ===== 添加按钮 ===== -->
    <view class="add-btn" @click="goToSearch">
      <text class="add-icon">+</text>
      <text class="add-label">添加食物</text>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import { onShow, onLoad } from '@dcloudio/uni-app'
import { get, del } from '@/utils/request.js'
import dayjs from 'dayjs'

// 当前查看的日期
const selectedDate = ref(dayjs().format('YYYY-MM-DD'))
const displayDate = computed(() => {
  const d = dayjs(selectedDate.value)
  const today = dayjs().format('YYYY-MM-DD')
  if (selectedDate.value === today) return '今天'
  const yesterday = dayjs().subtract(1, 'day').format('YYYY-MM-DD')
  if (selectedDate.value === yesterday) return '昨天'
  return d.format('M月D日')
})

// 餐别筛选
const mealTabs = [
  { label: '全部', value: '' },
  { label: '早餐', value: 'breakfast' },
  { label: '午餐', value: 'lunch' },
  { label: '晚餐', value: 'dinner' },
  { label: '加餐', value: 'snack' },
]
const activeMeal = ref('')

// 记录列表
const records = ref([])
const summary = ref({
  totalCalories: 0,
  totalProtein: 0,
  totalFat: 0,
  totalCarbs: 0,
})

// 按餐别筛选
const filteredRecords = computed(() => {
  if (!activeMeal.value) return records.value
  return records.value.filter(r => r.mealType === activeMeal.value)
})

// 加载数据
async function loadRecords() {
  try {
    const data = await get('/api/diet/records', { record_date: selectedDate.value })
    records.value = data.items || []
    summary.value = {
      totalCalories: data.totalCalories || 0,
      totalProtein: data.totalProtein || 0,
      totalFat: data.totalFat || 0,
      totalCarbs: data.totalCarbs || 0,
    }
  } catch (e) {
    console.error('加载饮食记录失败:', e)
  }
}

// 日期切换
function changeDate(delta) {
  selectedDate.value = dayjs(selectedDate.value).add(delta, 'day').format('YYYY-MM-DD')
  loadRecords()
}

// 删除记录（长按触发）
function deleteRecord(id) {
  uni.showModal({
    title: '删除记录',
    content: '确定要删除这条饮食记录吗？',
    success: async (res) => {
      if (res.confirm) {
        await del(`/api/diet/records/${id}`)
        await loadRecords()
        uni.showToast({ title: '已删除', icon: 'success' })
      }
    },
  })
}

// 跳转食物搜索
function goToSearch() {
  // 传递当前日期以便搜索页创建记录时使用
  uni.navigateTo({
    url: `/pages/diet-search/diet-search?date=${selectedDate.value}`
  })
}

// 页面加载和显示时刷新数据
onLoad(() => { loadRecords() })
onShow(() => { loadRecords() })
</script>

<style lang="scss" scoped>
/* ===== 日期栏 ===== */
.date-bar {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 16rpx 0;
  background: #fff;
}
.date-arrow {
  font-size: 48rpx;
  color: $primary-color;
  padding: 0 32rpx;
}
.date-text {
  font-size: 32rpx;
  font-weight: bold;
  min-width: 160rpx;
  text-align: center;
}

/* ===== 汇总卡片 ===== */
.summary-card {
  display: flex;
  justify-content: space-around;
  margin: 16rpx 24rpx;
  padding: 24rpx;
  background: #fff;
  border-radius: 16rpx;
  box-shadow: $shadow-card;
}
.summary-item {
  text-align: center;
}
.sum-num {
  font-size: 36rpx;
  font-weight: bold;
  color: $primary-color;
  display: block;
}
.sum-label {
  font-size: 22rpx;
  color: $text-hint;
}

/* ===== 餐别 Tab ===== */
.meal-tabs {
  display: flex;
  margin: 0 24rpx 16rpx;
  background: #fff;
  border-radius: 12rpx;
  overflow: hidden;
}
.meal-tab {
  flex: 1;
  text-align: center;
  padding: 16rpx 0;
  font-size: 26rpx;
  color: $text-secondary;
  transition: all 0.2s;
}
.meal-tab.active {
  background: $primary-color;
  color: #fff;
}

/* ===== 记录列表 ===== */
.record-list {
  padding: 0 24rpx;
}
.record-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 24rpx;
  margin-bottom: 12rpx;
  background: #fff;
  border-radius: 12rpx;
  box-shadow: $shadow-card;
}
.record-name {
  font-size: 30rpx;
  font-weight: 500;
  display: block;
}
.record-amount {
  font-size: 24rpx;
  color: $text-hint;
  margin-top: 4rpx;
}
.cal-value {
  font-size: 30rpx;
  font-weight: bold;
  color: $text-primary;
}
.cal-macro {
  font-size: 22rpx;
  color: $text-hint;
  display: block;
  margin-top: 4rpx;
}

/* ===== 空状态 ===== */
.empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 100rpx 0;
}
.empty-text { font-size: 30rpx; color: $text-hint; }
.empty-hint { font-size: 24rpx; color: $text-hint; margin-top: 8rpx; }

/* ===== 添加按钮 ===== */
.add-btn {
  position: fixed;
  bottom: 120rpx;
  right: 40rpx;
  width: 120rpx;
  height: 120rpx;
  background: linear-gradient(135deg, $primary-color, $primary-dark);
  border-radius: 50%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  box-shadow: 0 8rpx 24rpx rgba(76, 175, 80, 0.4);
}
.add-icon {
  font-size: 48rpx;
  color: #fff;
  font-weight: bold;
}
.add-label {
  font-size: 20rpx;
  color: #fff;
}
</style>
