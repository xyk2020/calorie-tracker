<!-- ========================================
  weight-log.vue - 体重记录页

  功能：
  - 手动录入体重和日期
  - 查看体重历史记录列表
  - 删除记录（长按）
  ======================================== -->
<template>
  <view class="weight-page">
    <!-- ===== 录入区 ===== -->
    <view class="card">
      <text class="card-title">记录体重</text>
      <view class="input-row">
        <input
          class="weight-input"
          v-model="weightValue"
          type="digit"
          placeholder="输入体重"
        />
        <text class="weight-unit">kg</text>
        <button class="save-btn" @click="addWeight">保存</button>
      </view>
    </view>

    <!-- ===== 历史记录 ===== -->
    <view class="card" v-if="records.length > 0">
      <text class="card-title">历史记录</text>
      <view
        v-for="r in records"
        :key="r.id"
        class="record-row"
        @longpress="deleteWeight(r.id)"
      >
        <text class="rec-date">{{ r.recordDate }}</text>
        <text class="rec-weight">{{ r.weight }} kg</text>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { get, post, del } from '@/utils/request.js'
import dayjs from 'dayjs'

const weightValue = ref('')
const records = ref([])

async function loadRecords() {
  try {
    const data = await get('/api/weight/records', { days: 90 })
    records.value = data.records || []
  } catch (e) {
    console.error('加载体重记录失败:', e)
  }
}

async function addWeight() {
  const w = parseFloat(weightValue.value)
  if (!w || w <= 0) {
    uni.showToast({ title: '请输入有效体重', icon: 'none' })
    return
  }
  await post('/api/weight/records', {
    weight: w,
    recordDate: dayjs().format('YYYY-MM-DD'),
  })
  weightValue.value = ''
  uni.showToast({ title: '已保存', icon: 'success' })
  loadRecords()
}

function deleteWeight(id) {
  uni.showModal({
    title: '删除记录',
    content: '确定删除这条体重记录吗？',
    success: async (res) => {
      if (res.confirm) {
        await del(`/api/weight/records/${id}`)
        await loadRecords()
        uni.showToast({ title: '已删除', icon: 'success' })
      }
    },
  })
}

onShow(() => { loadRecords() })
</script>

<style lang="scss" scoped>
.card-title { font-size: 30rpx; font-weight: bold; margin-bottom: 16rpx; display: block; }
/* ===== 录入区 ===== */
.input-row { display: flex; align-items: center; gap: 12rpx; }
.weight-input {
  flex: 1; height: 80rpx; background: $bg-color; border-radius: 12rpx;
  padding: 0 20rpx; font-size: 36rpx; text-align: center;
}
.weight-unit { font-size: 28rpx; color: $text-secondary; }
.save-btn {
  height: 80rpx; padding: 0 32rpx; background: $primary-color;
  color: #fff; font-size: 28rpx; border-radius: 12rpx;
  display: flex; align-items: center; justify-content: center;
}

/* ===== 历史记录 ===== */
.record-row {
  display: flex; justify-content: space-between; align-items: center;
  padding: 20rpx 0; border-bottom: 1rpx solid $border-color;
}
.record-row:last-child { border-bottom: none; }
.rec-date { font-size: 28rpx; color: $text-secondary; }
.rec-weight { font-size: 28rpx; font-weight: bold; color: $primary-color; }
</style>
