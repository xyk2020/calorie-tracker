<!-- ========================================
  App.vue - uni-app 根组件

  整个应用的入口组件，在此配置：
  - 全局生命周期（onLaunch, onShow, onHide）
  - 全局样式
  ======================================== -->
<script setup>
import { onLaunch, onShow, onHide } from '@dcloudio/uni-app'

// 应用启动时执行
onLaunch(() => {
  console.log('[App] 应用启动')

  // 检查本地是否有缓存的 token，如果有则恢复登录状态
  const token = uni.getStorageSync('access_token')
  if (token) {
    console.log('[App] 已有登录 Token')
  }
})

// 应用从后台进入前台
onShow(() => {
  console.log('[App] 应用显示')
})

// 应用从前台进入后台
onHide(() => {
  console.log('[App] 应用隐藏')
})
</script>

<style lang="scss">
/* ===== 全局样式变量 ===== */
/* uni-app 会将这些 CSS 变量注入到所有页面 */
page {
  --primary-color: #4CAF50;
  --primary-dark: #388E3C;
  --primary-light: #C8E6C9;
  --danger-color: #F44336;
  --warning-color: #FF9800;
  --text-primary: #333333;
  --text-secondary: #666666;
  --text-hint: #999999;
  --bg-color: #F5F5F5;
  --card-bg: #FFFFFF;
  --border-color: #E0E0E0;

  font-family: -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Helvetica, 'PingFang SC', sans-serif;
  font-size: 28rpx;
  color: var(--text-primary);
  background-color: var(--bg-color);
}

/* ===== 重置样式 ===== */
view, text, image, scroll-view, input, button {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

/* ===== 工具类 ===== */
.flex-center {
  display: flex;
  align-items: center;
  justify-content: center;
}

.flex-between {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.card {
  background: var(--card-bg);
  border-radius: 16rpx;
  padding: 24rpx;
  margin: 20rpx;
  box-shadow: 0 2rpx 12rpx rgba(0, 0, 0, 0.06);
}

.text-primary {
  color: var(--primary-color);
}

.text-hint {
  color: var(--text-hint);
  font-size: 24rpx;
}
</style>
