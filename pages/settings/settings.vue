<!-- ========================================
  settings.vue - 设置页 (Apple 风格)

  默认展示只读数据，点击"编辑"按钮进入编辑模式。
  BMR 和热量预算实时预览。
  ======================================== -->
<template>
  <scroll-view class="page" scroll-y>
    <!-- 只读展示模式 -->
    <template v-if="!editing">
      <view class="card profile-card">
        <view class="flex-row gap12">
          <view class="avatar-ring" :style="{background:goalColor(form.goal)}">{{ goalEmoji(form.goal) }}</view>
          <view style="flex:1;">
            <view class="flex-between"><text class="card-title">身体数据</text><button class="btn btn-ghost btn-sm" @click="editing=true">编辑</button></view>
            <view class="flex-row" style="gap:20px;margin-top:6px;">
              <text class="hero-stat">{{ form.currentWeight }}<text class="unit"> kg</text></text>
              <text class="hero-stat">{{ form.height }}<text class="unit"> cm</text></text>
              <text class="hero-stat">{{ form.age }}<text class="unit"> 岁</text></text>
            </view>
          </view>
        </view>
        <view class="tag-row">
          <text class="tag">{{ form.gender==='male'?'♂ 男':'♀ 女' }}</text>
          <text class="tag green">{{ goalLabel(form.goal) }}</text>
          <text class="tag">{{ activityLabel(form.activityLevel) }}</text>
        </view>
        <view class="budget-bar">
          <view class="flex-between"><text>每日热量目标</text><text class="kcal">{{ profile.dailyCalorieTarget || form.dailyTarget }} kcal</text></view>
          <view class="flex-between hint"><text>BMR {{ bmrPreview }} · {{ goalDesc(form.goal) }}</text><text>P{{ macroTargets.protein }} F{{ macroTargets.fat }} C{{ macroTargets.carbs }}g</text></view>
        </view>
      </view>
    </template>

    <!-- 编辑模式 -->
    <template v-if="editing">
      <view class="card">
        <view class="flex-between mb8"><text class="card-title">编辑身体数据</text><button class="btn btn-ghost btn-sm" @click="cancelEdit">取消</button></view>
        <view class="form-row"><text class="form-label">性别</text>
          <view class="switch-row"><view class="switch-opt" :class="{active:form.gender==='male'}" @click="form.gender='male'">男</view><view class="switch-opt" :class="{active:form.gender==='female'}" @click="form.gender='female'">女</view></view>
        </view>
        <view class="form-row"><text class="form-label">年龄</text><input class="form-input" v-model.number="form.age" type="number"/></view>
        <view class="form-row"><text class="form-label">身高 (cm)</text><input class="form-input" v-model.number="form.height" type="digit"/></view>
        <view class="form-row"><text class="form-label">体重 (kg)</text><input class="form-input" v-model.number="form.currentWeight" type="digit"/></view>
        <view class="form-row"><text class="form-label">目标体重 (kg)</text><input class="form-input" v-model.number="form.targetWeight" type="digit"/></view>

        <text class="form-label" style="margin-top:12px;">健身目标</text>
        <view class="goal-opts">
          <view v-for="g in goals" :key="g.v" class="goal-opt" :class="{active:form.goal===g.v}" @click="form.goal=g.v"><text class="goal-name">{{ g.l }}</text><text class="goal-desc">{{ g.d }}</text></view>
        </view>

        <text class="form-label" style="margin-top:12px;">活动水平</text>
        <picker :value="actIdx" :range="activities" range-key="l" @change="onActChange"><view class="picker-row"><text>{{ activities[actIdx]?.l }}</text><text class="picker-arrow">›</text></view></picker>

        <view class="preview-box mt8">
          <text class="preview-line">📐 BMR = {{ bmrFormula }} = {{ bmrPreview }} kcal</text>
          <text class="preview-line">📊 TDEE = {{ tdeePreview }} kcal</text>
          <text class="preview-line">🎯 推荐摄入 = {{ targetPreview }} kcal</text>
        </view>

        <button class="btn btn-primary save-btn" @click="save">💾 保存设置</button>
      </view>
    </template>
  </scroll-view>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useUserStore } from '@/stores/user.js'

const userStore = useUserStore()
const editing = ref(false)

const form = ref({ gender:'male',age:25,height:170,currentWeight:70,targetWeight:65,goal:'lose',activityLevel:1.55,dailyTarget:2000 })

const goals = [{v:'lose',l:'减脂',d:'约 -500 kcal/天'},{v:'gain',l:'增肌',d:'约 +300 kcal/天'},{v:'maintain',l:'维持',d:'保持当前体重'}]
const activities = [{v:1.2,l:'1.2 久坐少动'},{v:1.375,l:'1.375 轻度活动'},{v:1.55,l:'1.55 中度活动'},{v:1.725,l:'1.725 高度活动'},{v:1.9,l:'1.9 极高活动'}]
const actIdx = computed(() => activities.findIndex(a=>a.v===form.value.activityLevel))

const bmrPreview = computed(() => { const b=10*form.value.currentWeight+6.25*form.value.height-5*form.value.age; return Math.round(form.value.gender==='male'?b+5:b-161) })
const bmrFormula = computed(() => { const w=form.value.currentWeight,h=form.value.height,a=form.value.age; const base=`10×${w}+6.25×${h}-5×${a}`; return form.value.gender==='male'?`${base}+5`: `${base}-161` })
const tdeePreview = computed(() => Math.round(bmrPreview.value*form.value.activityLevel))
const targetPreview = computed(() => { const tdee=bmrPreview.value*form.value.activityLevel; if(form.value.goal==='lose')return Math.max(1200,Math.round(tdee-500)); if(form.value.goal==='gain')return Math.round(tdee+300); return Math.round(tdee) })
const macroTargets = computed(() => { const cals=targetPreview.value; let pp,fp,cp; const g=form.value.goal; if(g==='lose'){pp=.35;fp=.25;cp=.40}else if(g==='gain'){pp=.30;fp=.20;cp=.50}else{pp=.25;fp=.30;cp=.45}; return {protein:Math.round(cals*pp/4*10)/10,fat:Math.round(cals*fp/9*10)/10,carbs:Math.round(cals*cp/4*10)/10} })

const profile = computed(() => userStore.profile)
function sync() { const p=profile.value; form.value={gender:p.gender||'male',age:p.age||25,height:p.height||170,currentWeight:p.currentWeight||70,targetWeight:p.targetWeight||65,goal:p.goal||'lose',activityLevel:p.activityLevel||1.55,dailyTarget:p.dailyCalorieTarget||2000} }

watch(profile, sync, {immediate:true})

function onActChange(e) { form.value.activityLevel=activities[parseInt(e.detail.value)].v }
function cancelEdit() { sync(); editing.value=false }

async function save() {
  const m=macroTargets.value
  await userStore.updateProfile({...form.value,dailyCalorieTarget:targetPreview.value,proteinTarget:m.protein,fatTarget:m.fat,carbsTarget:m.carbs,currentWeight:form.value.currentWeight})
  editing.value=false; uni.showToast({title:'已保存',icon:'success'})
}

function goalLabel(g){return{lose:'🎯 减脂',gain:'💪 增肌',maintain:'⚖️ 维持'}[g]||''}
function goalDesc(g){return{lose:'热量缺口 -500',gain:'热量盈余 +300',maintain:'维持体重'}[g]||''}
function goalColor(g){return{lose:'linear-gradient(135deg,#FF9500,#FF3B30)',gain:'linear-gradient(135deg,#34C759,#007AFF)',maintain:'linear-gradient(135deg,#5AC8FA,#34C759)'}[g]||'#eee'}
function goalEmoji(g){return{lose:'🎯',gain:'💪',maintain:'⚖️'}[g]||'😊'}
function activityLabel(a){const m={1.2:'久坐',1.375:'轻度运动',1.55:'中等运动',1.725:'经常运动',1.9:'高强度运动'};return '🏃 '+ (m[a]||a)}
</script>

<style lang="scss" scoped>
.page { height:100vh; padding:16rpx 24rpx 40rpx; }
.card { background:#fff; border-radius:24rpx; padding:28rpx; margin-bottom:20rpx; box-shadow:0 2rpx 12rpx rgba(0,0,0,0.04); }
.card-title { font-size:32rpx; font-weight:700; }

/* 只读展示 */
.avatar-ring { width:100rpx; height:100rpx; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:44rpx; flex-shrink:0; }
.hero-stat { font-size:40rpx; font-weight:700; }
.unit { font-size:22rpx; font-weight:400; color:#999; }
.tag-row { display:flex; gap:10rpx; margin-top:16rpx; flex-wrap:wrap; }
.tag { padding:6rpx 20rpx; border-radius:24rpx; font-size:24rpx; background:rgba(0,0,0,0.04); font-weight:500; }
.tag.green { background:rgba(52,199,89,0.1); color:#34C759; }
.budget-bar { border-top:1rpx solid #E5E5EA; margin-top:16rpx; padding-top:16rpx; }
.kcal { font-size:40rpx; font-weight:700; color:#34C759; }
.hint { font-size:24rpx; color:#999; }

/* 编辑模式 */
.form-row { display:flex; align-items:center; justify-content:space-between; padding:18rpx 0; border-bottom:1rpx solid #F2F2F7; }
.form-label { font-size:28rpx; color:#333; flex-shrink:0; display:block; }
.form-input { width:320rpx; height:56rpx; text-align:right; font-size:28rpx; }
.switch-row { display:flex; gap:8rpx; }
.switch-opt { padding:8rpx 28rpx; border-radius:20rpx; font-size:26rpx; background:#F2F2F7; color:#666; transition:all 0.2s; }
.switch-opt.active { background:#007AFF; color:#fff; }
.goal-opts { display:flex; flex-direction:column; gap:10rpx; margin-top:8rpx; }
.goal-opt { padding:16rpx 20rpx; border-radius:14rpx; border:2rpx solid #E5E5EA; }
.goal-opt.active { border-color:#007AFF; background:rgba(0,122,255,0.04); }
.goal-name { font-size:28rpx; font-weight:600; display:block; }
.goal-desc { font-size:22rpx; color:#999; display:block; margin-top:4rpx; }
.picker-row { display:flex; justify-content:space-between; align-items:center; padding:16rpx 0; font-size:28rpx; }
.picker-arrow { color:#C7C7CC; font-size:36rpx; }
.preview-box { padding:20rpx; background:#F2F2F7; border-radius:14rpx; }
.preview-line { display:block; font-size:26rpx; color:#333; line-height:1.8; }
.save-btn { width:100%; padding:24rpx; font-size:32rpx; border-radius:20rpx; margin-top:24rpx; }
.btn-ghost { background:rgba(0,122,255,0.08); color:#007AFF; border:none; padding:8rpx 20rpx; border-radius:20rpx; font-size:24rpx; }
.btn-primary { background:#007AFF; color:#fff; border:none; }
</style>
