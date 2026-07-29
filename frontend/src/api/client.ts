import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios'
import { getToken, getRefreshToken, setTokens, removeTokens } from '@/utils/token'
import { ElMessage } from 'element-plus'
import router from '@/router'

const http = axios.create({
  baseURL: '/api',
  timeout: 15000,
})

// Request interceptor — attach Bearer token
http.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = getToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Response interceptor — unwrap envelope, handle 401/403/500
http.interceptors.response.use(
  (response) => response.data,
  async (error: AxiosError<{ detail?: string }>) => {
    const status = error.response?.status
    const detail = error.response?.data?.detail

    if (status === 401 && !error.config?.url?.includes('/auth/login')) {
      // Attempt token refresh
      const refreshToken = getRefreshToken()
      if (refreshToken) {
        try {
          const res = await axios.get('/api/auth/refresh', {
            headers: { Authorization: `Bearer ${refreshToken}` },
          })
          if (res.data?.code === 200) {
            setTokens(res.data.data.access_token, refreshToken)
            if (error.config) {
              error.config.headers.Authorization = `Bearer ${res.data.data.access_token}`
              return http(error.config)
            }
          }
        } catch {
          // Refresh failed — proceed to logout
        }
      }
      removeTokens()
      router.push('/login')
      ElMessage.error('登录已过期，请重新登录')
    } else if (status === 403) {
      ElMessage.error(detail || '没有权限执行此操作')
    } else if (status === 500) {
      ElMessage.error('服务器内部错误')
    }

    return Promise.reject(error)
  },
)

export default http
