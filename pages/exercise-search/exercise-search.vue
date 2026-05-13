<!-- ========================================
  exercise-search.vue - 运动搜索页 (Apple 风格)

  分类快捷筛选 → 模糊搜索 → 选时长 → 添加
  ======================================== -->
<template>
  <view class="page">
    <view class="search-bar">
      <input class="search-input" v-model="keyword" placeholder="搜索运动名称" confirm-type="search" @confirm="doSearch" />
    </view>

    <!-- 分类筛选 -->
    <scroll-view class="cat-scroll" scroll-x enable-flex>
      <view class="cat-chip" :class="{ active: activeCat === '' }" @click="activeCat='';doSearch()">
        <text class="cat-icon">🔥</text>全部
      </view>
      <view v-for="c in categories" :key="c.name" class="cat-chip"
        :class="{ active: activeCat === c.name }" @click="activeCat=activeCat===c.name?'':c.name;doSearch()">
        <text class="cat-icon">{{ c.icon }}</text>{{ c.name }}
      </view>
    </scroll-view>

    <scroll-view class="list" scroll-y>
      <view v-for="ex in list" :key="ex.id" class="item-card" @click="selectEx(ex)">
        <view class="item-icon" :style="{ background: catBg(ex.category) }">
          <text>{{ catIcon(ex.category) }}</text>
        </view>
        <view class="item-info">
          <text class="item-name">{{ ex.name }}</text>
          <text class="item-meta">MET {{ ex.met }} · {{ ex.category }}</text>
        </view>
      </view>
      <view v-if="list.length===0 && keyword" class="empty">未找到相关运动</view>
    </scroll-view>

    <!-- 时长弹窗 -->
    <view class="sheet-mask" v-if="selected" @click="selected=null">
      <view class="sheet" @click.stop>
        <view class="sheet-bar"></view>
        <view class="sheet-title">{{ selected.name }}</view>
        <text class="sheet-sub">MET {{ selected.met }}</text>

        <view class="input-row">
          <text class="input-label">运动时长</text>
          <input class="amount-input" v-model.number="duration" type="number" placeholder="分钟" />
          <text class="input-unit">分钟</text>
        </view>

        <view v-if="duration>0" class="calc-box orange-bg">
          <text class="calc-text bold">预计消耗: {{ calcCalories }} kcal</text>
          <text class="calc-text hint">公式: {{ selected.met }} MET × {{ userWeight }}kg × {{ (duration/60).toFixed(2) }}h</text>
        </view>

        <button class="save-btn orange-btn" @click="submit">确认添加</button>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { get, post } from '@/utils/request.js'
import { calcExerciseCalories } from '@/utils/calorie.js'
import { useUserStore } from '@/stores/user.js'

const userStore = useUserStore()
const recordDate = ref('')
onLoad(opt => { if (opt.date) recordDate.value = opt.date })

const categories = ref([])
const activeCat = ref('')
const CAT_ICONS = { 跑步:'🏃',步行:'🚶',游泳:'🏊',骑行:'🚴',有氧:'💓',力量:'🏋️',瑜伽:'🧘',武术:'🥊',球类:'⚽',户外:'🏔️',舞蹈:'💃',日常:'🏠' }
const CAT_BGS = { 跑步:'#FBE9E7',步行:'#F1F8E9',游泳:'#E3F2FD',骑行:'#FFF3E0',有氧:'#FCE4EC',力量:'#FFEBEE',瑜伽:'#F3E5F5',武术:'#E8EAF6',球类:'#E8F5E9',户外:'#ECEFF1',舞蹈:'#FCE4EC',日常:'#EFEBE9' }
function catIcon(c) { return CAT_ICONS[c] || '💪' }
function catBg(c) { return CAT_BGS[c] || '#F5F5F5' }

async function loadCats() {
  try { const d = await get('/api/exercises/categories'); categories.value = d.categories || [] } catch(e){}
}
loadCats()

const keyword = ref('')
const list = ref([])
async function doSearch() {
  let url = '/api/exercises/search?page_size=50'
  if (keyword.value) url += '&keyword=' + encodeURIComponent(keyword.value)
  if (activeCat.value) url += '&category=' + encodeURIComponent(activeCat.value)
  try { const d = await get(url); list.value = d.items || [] } catch(e){}
}

const selected = ref(null)
const duration = ref(30)
const userWeight = computed(() => userStore.profile.currentWeight)
const calcCalories = computed(() => selected.value ? calcExerciseCalories(selected.value.met, userWeight.value, duration.value) : 0)
function selectEx(e) { selected.value = e; duration.value = 30 }

async function submit() {
  if (!duration.value) return uni.showToast({ title:'请输入时长', icon:'none' })
  await post('/api/exercise/records', {
    exerciseId: selected.value.id, exerciseName: selected.value.name, duration: duration.value,
    met: selected.value.met, calories: calcCalories.value, recordDate: recordDate.value,
  })
  uni.showToast({ title:'已添加', icon:'success' })
  setTimeout(() => uni.navigateBack(), 800)
}
</script>

<style lang="scss" scoped>
.page { padding:0 24rpx 40rpx; }
.search-input { height:80rpx; background:#fff; border-radius:20rpx; padding:0 24rpx; font-size:30rpx; border:2rpx solid #E5E5EA; margin-bottom:16rpx; }
.cat-scroll { white-space:nowrap; margin-bottom:16rpx; height:64rpx; }
.cat-chip {
  display:inline-flex; align-items:center; gap:6rpx; padding:8rpx 20rpx; border-radius:32rpx;
  font-size:24rpx; background:#fff; box-shadow:0 1rpx 4rpx rgba(0,0,0,0.04);
  margin-right:10rpx; transition:all 0.2s;
}
.cat-chip.active { background:#FF9500; color:#fff; }
.cat-icon { font-size:28rpx; }
.list { height:calc(100vh - 260rpx); }
.item-card {
  display:flex; align-items:center; gap:16rpx; padding:20rpx; margin-bottom:12rpx;
  background:#fff; border-radius:16rpx; box-shadow:0 1rpx 4rpx rgba(0,0,0,0.04);
}
.item-icon {
  width:72rpx; height:72rpx; border-radius:16rpx; display:flex;
  align-items:center; justify-content:center; font-size:32rpx; flex-shrink:0;
}
.item-info { flex:1; }
.item-name { font-size:30rpx; font-weight:600; display:block; }
.item-meta { font-size:24rpx; color:#999; }
.empty { text-align:center; color:#999; padding:60rpx 0; }

/* Sheet */
.sheet-mask { position:fixed; inset:0; background:rgba(0,0,0,0.4); z-index:100; display:flex; align-items:flex-end; }
.sheet { width:100%; background:#fff; border-radius:32rpx 32rpx 0 0; padding:32rpx 28rpx 60rpx; }
.sheet-bar { width:60rpx; height:6rpx; background:#ddd; border-radius:3rpx; margin:0 auto 20rpx; }
.sheet-title { font-size:34rpx; font-weight:700; }
.sheet-sub { font-size:24rpx; color:#999; display:block; margin-top:8rpx; }
.input-row { display:flex; align-items:center; margin-top:28rpx; }
.input-label { font-size:28rpx; color:#666; width:120rpx; }
.amount-input { flex:1; height:72rpx; background:#F2F2F7; border-radius:16rpx; padding:0 20rpx; font-size:32rpx; text-align:center; }
.input-unit { font-size:26rpx; color:#999; margin-left:12rpx; }
.calc-box { margin-top:16rpx; padding:16rpx; background:#FFF3E0; border-radius:12rpx; }
.calc-text { font-size:26rpx; color:#333; }
.calc-text.bold { font-weight:700; color:#E65100; }
.calc-text.hint { font-size:22rpx; color:#999; margin-top:4rpx; display:block; }
.save-btn {
  margin-top:32rpx; height:88rpx; color:#fff; font-size:32rpx;
  border-radius:20rpx; display:flex; align-items:center; justify-content:center; font-weight:700;
}
.save-btn { background:#FF9500; }
</style>
