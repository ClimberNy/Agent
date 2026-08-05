import axios from 'axios'
import { ElMessage } from 'element-plus'

const PUBLIC_PATHS = ['/login', '/admin/login', '/register']

const service = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api',
  timeout: 60000,
})

service.interceptors.request.use(
  (config) => {
    const path = config.url || ''

    // Admin routes (exclude login)
    if (path.startsWith('/admin') && !path.includes('/login')) {
      const token = sessionStorage.getItem('admin_token')
      if (token) {
        config.headers.Authorization = `Bearer ${token}`
      }
    }
    // User routes (exclude login/register)
    else if (!PUBLIC_PATHS.some(p => path.includes(p))) {
      const token = sessionStorage.getItem('access_token')
      if (token) {
        config.headers.Authorization = `Bearer ${token}`
      }
    }
    return config
  },
  (error) => Promise.reject(error)
)

service.interceptors.response.use(
  (response) => {
    const res = response.data
    if (res.code !== undefined && res.code !== 200 && res.code !== 0) {
      ElMessage.error(res.message || '请求失败')
      return Promise.reject(res)
    }
    return res
  },
  (error) => {
    if (error.response?.status === 401) {
      const isAdminPath = error.config?.url?.startsWith('/admin')
      if (!PUBLIC_PATHS.some(p => error.config?.url?.includes(p))) {
        ElMessage.error(isAdminPath ? '管理员登录已过期' : '登录已过期，请重新登录')
        sessionStorage.removeItem(isAdminPath ? 'admin_token' : 'access_token')
        // Use location for redirect (avoids useRouter in module scope)
        window.location.href = isAdminPath ? '/admin/login' : '/login'
        return Promise.reject(error)
      }
    }
    ElMessage.error(error.response?.data?.detail || error.message || '服务器错误')
    return Promise.reject(error)
  }
)

export default service
