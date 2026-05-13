// ========================================
// request.js - HTTP 请求封装
//
// 自动根据运行环境切换 API 地址：
// - 开发环境（H5 / 本地调试）：localhost
// - 生产环境（微信小程序）：你的服务器域名
//
// ⚠️ 部署前必须修改 PROD_BASE_URL 为你的域名！
// ========================================

// 生产环境 API 地址（替换为你的域名）
// 微信小程序要求必须 HTTPS + 已备案域名
const PROD_BASE_URL = 'https://calorie.iconvibe.asia'

// 开发环境 API 地址
const DEV_BASE_URL = 'http://localhost:8000'

// 自动判断：微信小程序运行时使用生产地址，本地调试使用开发地址
// #ifdef MP-WEIXIN
const BASE_URL = PROD_BASE_URL
// #endif
// #ifndef MP-WEIXIN
const BASE_URL = DEV_BASE_URL
// #endif

/**
 * 发起 HTTP 请求
 */
export function request(url, options = {}) {
  const { method = 'GET', data = {}, header = {} } = options
  const token = uni.getStorageSync('access_token')

  return new Promise((resolve, reject) => {
    uni.request({
      url: BASE_URL + url,
      method,
      data,
      header: {
        'Content-Type': 'application/json',
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...header,
      },
      success(res) {
        const { statusCode, data: resData } = res
        if (statusCode >= 200 && statusCode < 300) {
          resolve(resData)
          return
        }
        if (statusCode === 401) {
          uni.removeStorageSync('access_token')
          uni.showToast({ title: '登录已过期，请重新登录', icon: 'none', duration: 2000 })
          reject(new Error('Token 已过期'))
          return
        }
        const msg = resData?.detail || `请求失败 (${statusCode})`
        uni.showToast({ title: msg, icon: 'none' })
        reject(new Error(msg))
      },
      fail(err) {
        uni.showToast({ title: '网络连接失败', icon: 'none' })
        reject(err)
      },
    })
  })
}

export function get(url, params = {}) {
  const query = Object.keys(params)
    .filter(k => params[k] !== undefined && params[k] !== null && params[k] !== '')
    .map(k => `${encodeURIComponent(k)}=${encodeURIComponent(params[k])}`)
    .join('&')
  return request(query ? `${url}?${query}` : url, { method: 'GET' })
}

export function post(url, data = {}) { return request(url, { method: 'POST', data }) }
export function put(url, data = {}) { return request(url, { method: 'PUT', data }) }
export function del(url) { return request(url, { method: 'DELETE' }) }
