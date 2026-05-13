// ========================================
// main.js - uni-app 入口文件
//
// 创建 Vue 应用实例，注册 Pinia 状态管理和全局组件。
// ========================================
import { createSSRApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'

/**
 * 导出 createApp 函数
 * uni-app 会调用此函数来创建应用实例
 */
export function createApp() {
  // 创建 Vue 3 应用实例
  const app = createSSRApp(App)

  // 安装 Pinia 状态管理
  const pinia = createPinia()
  app.use(pinia)

  return {
    app,
    pinia,
  }
}
