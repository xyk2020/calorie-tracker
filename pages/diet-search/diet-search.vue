<!-- ========================================
  diet-search.vue - 食物搜索页 (Apple 风格)

  分类快捷筛选 → 模糊搜索 → 选份量 → 选餐别 → 添加
  ======================================== -->
<template>
  <view class="page">
    <!-- 搜索栏 -->
    <view class="search-bar">
      <input class="search-input" v-model="keyword" placeholder="搜索食物名称" confirm-type="search" @confirm="doSearch" />
    </view>

    <!-- 分类筛选 -->
    <scroll-view class="cat-scroll" scroll-x enable-flex>
      <view class="cat-chip" :class="{ active: activeCat === '' }" @click="activeCat='';doSearch()">
        <text class="cat-icon">🔥</text>全部
      </view>
      <view v-for="c in categories" :key="c.name" class="cat-chip"
        :class="{ active: activeCat === c.name }" @click="activeCat = activeCat===c.name ? '' : c.name;doSearch()">
        <text class="cat-icon">{{ c.icon }}</text>{{ c.name }}
      </view>
    </scroll-view>

    <!-- 搜索结果 -->
    <scroll-view class="food-list" scroll-y>
      <view v-for="food in foodList" :key="food.id" class="food-card" @click="selectFood(food)">
        <view class="food-icon" :style="{ background: catBg(food.category) }">
          <text>{{ catIcon(food.category) }}</text>
        </view>
        <view class="food-info">
          <text class="food-name">{{ food.name }}</text>
          <text class="food-meta">{{ food.calories }} kcal / {{ food.unit }}</text>
        </view>
        <view class="food-right">
          <text class="food-tag" :style="{ background: catBg(food.category) }">{{ food.category }}</text>
          <text class="food-macros">P{{ food.protein }} F{{ food.fat }} C{{ food.carbs }}</text>
        </view>
      </view>
      <view v-if="foodList.length===0 && keyword" class="empty">未找到"{{ keyword }}"相关食物</view>
    </scroll-view>

    <!-- 份量弹窗 -->
    <view class="sheet-mask" v-if="selected" @click="selected=null">
      <view class="sheet" @click.stop>
        <view class="sheet-bar"></view>
        <view class="sheet-title">{{ selected.name }}</view>
        <text class="sheet-sub">{{ selected.calories }} kcal / {{ selected.unit }}</text>

        <view class="input-row">
          <text class="input-label">份量</text>
          <input class="amount-input" v-model.number="amount" type="digit" placeholder="输入份量" />
          <text class="input-unit">g</text>
        </view>

        <view v-if="amount>0" class="calc-box">
          <text class="calc-text">≈ {{ calcCalories }} kcal | 蛋白{{ calcProtein }}g | 脂肪{{ calcFat }}g | 碳水{{ calcCarbs }}g</text>
        </view>

        <view class="meal-row">
          <text class="input-label">餐别</text>
          <view class="meal-chips">
            <view v-for="m in mealTypes" :key="m.v" class="meal-chip" :class="{active:mealType===m.v}" @click="mealType=m.v">{{ m.l }}</view>
          </view>
        </view>

        <button class="save-btn" @click="submit">确认添加</button>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { get, post } from '@/utils/request.js'

const recordDate = ref('')
onLoad(opt => { if (opt.date) recordDate.value = opt.date })

// 分类与图标
const categories = ref([])
const activeCat = ref('')
const CAT_ICONS = { 主食:'🍚',肉类:'🥩',水产:'🐟',蛋奶:'🥚',蔬菜:'🥬',水果:'🍎',坚果:'🥜',零食:'🍪',饮品:'🥤',中餐:'🍳',速食:'🍝',调味品:'🧂',补剂:'💊',其他:'📦' }
const CAT_BGS = { 主食:'#FFF3E0',肉类:'#FFEBEE',水产:'#E3F2FD',蛋奶:'#FFF8E1',蔬菜:'#E8F5E9',水果:'#FCE4EC',坚果:'#EFEBE9',零食:'#FBE9E7',饮品:'#E0F7FA',中餐:'#FFF8E1',速食:'#ECEFF1',调味品:'#F5F5F5',补剂:'#EDE7F6',其他:'#ECEFF1' }
function catIcon(c) { return CAT_ICONS[c] || '🍽️' }
function catBg(c) { return CAT_BGS[c] || '#F5F5F5' }

// 加载分类
async function loadCats() {
  try { const d = await get('/api/foods/categories'); categories.value = d.categories || [] } catch(e){}
}
loadCats()

// 搜索
const keyword = ref('')
const foodList = ref([])
async function doSearch() {
  let url = '/api/foods/search?page_size=50'
  if (keyword.value) url += '&keyword=' + encodeURIComponent(keyword.value)
  if (activeCat.value) url += '&category=' + encodeURIComponent(activeCat.value)
  try { const d = await get(url); foodList.value = d.items || [] } catch(e){}
}

// 选择食物
const selected = ref(null)
const amount = ref(100)
const mealType = ref('lunch')
const mealTypes = [{l:'早餐',v:'breakfast'},{l:'午餐',v:'lunch'},{l:'晚餐',v:'dinner'},{l:'加餐',v:'snack'}]
function selectFood(f) { selected.value=f; amount.value=100 }

const calcCalories = computed(() => selected.value ? Math.round(selected.value.calories * amount.value / 100 * 10) / 10 : 0)
const calcProtein = computed(() => selected.value ? Math.round(selected.value.protein * amount.value / 100 * 10) / 10 : 0)
const calcFat = computed(() => selected.value ? Math.round(selected.value.fat * amount.value / 100 * 10) / 10 : 0)
const calcCarbs = computed(() => selected.value ? Math.round(selected.value.carbs * amount.value / 100 * 10) / 10 : 0)

async function submit() {
  if (!amount.value) return uni.showToast({ title:'请输入份量', icon:'none' })
  await post('/api/diet/records', {
    foodId: selected.value.id, foodName: selected.value.name, amount: amount.value, unit:'g',
    calories: calcCalories.value, protein: calcProtein.value, fat: calcFat.value, carbs: calcCarbs.value,
    mealType: mealType.value, recordDate: recordDate.value,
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
.cat-chip.active { background:#007AFF; color:#fff; }
.cat-icon { font-size:28rpx; }
.food-list { height:calc(100vh - 260rpx); }
.food-card {
  display:flex; align-items:center; gap:16rpx; padding:20rpx; margin-bottom:12rpx;
  background:#fff; border-radius:16rpx; box-shadow:0 1rpx 4rpx rgba(0,0,0,0.04);
}
.food-icon {
  width:72rpx; height:72rpx; border-radius:16rpx; display:flex;
  align-items:center; justify-content:center; font-size:32rpx; flex-shrink:0;
}
.food-info { flex:1; }
.food-name { font-size:30rpx; font-weight:600; display:block; }
.food-meta { font-size:24rpx; color:#999; }
.food-right { text-align:right; }
.food-tag { font-size:20rpx; padding:2rpx 10rpx; border-radius:8rpx; display:inline-block; margin-bottom:4rpx; }
.food-macros { font-size:22rpx; color:#999; display:block; }
.empty { text-align:center; color:#999; padding:60rpx 0; }

/* Bottom Sheet */
.sheet-mask { position:fixed; inset:0; background:rgba(0,0,0,0.4); z-index:100; display:flex; align-items:flex-end; }
.sheet { width:100%; background:#fff; border-radius:32rpx 32rpx 0 0; padding:32rpx 28rpx 60rpx; }
.sheet-bar { width:60rpx; height:6rpx; background:#ddd; border-radius:3rpx; margin:0 auto 20rpx; }
.sheet-title { font-size:34rpx; font-weight:700; }
.sheet-sub { font-size:24rpx; color:#999; display:block; margin-top:8rpx; }
.input-row { display:flex; align-items:center; margin-top:28rpx; }
.input-label { font-size:28rpx; color:#666; width:100rpx; }
.amount-input { flex:1; height:72rpx; background:#F2F2F7; border-radius:16rpx; padding:0 20rpx; font-size:32rpx; text-align:center; }
.input-unit { font-size:26rpx; color:#999; margin-left:12rpx; }
.calc-box { margin-top:16rpx; padding:16rpx; background:#F2F2F7; border-radius:12rpx; }
.calc-text { font-size:24rpx; color:#333; }
.meal-row { display:flex; align-items:center; margin-top:24rpx; }
.meal-chips { display:flex; gap:8rpx; flex:1; }
.meal-chip { padding:10rpx 24rpx; border-radius:20rpx; font-size:24rpx; background:#F2F2F7; color:#666; transition:all 0.2s; }
.meal-chip.active { background:#34C759; color:#fff; }
.save-btn {
  margin-top:32rpx; height:88rpx; background:#34C759; color:#fff; font-size:32rpx;
  border-radius:20rpx; display:flex; align-items:center; justify-content:center; font-weight:700;
}
</style>
