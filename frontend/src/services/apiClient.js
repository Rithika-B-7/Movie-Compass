import axios from 'axios'
import { tokenStore } from './tokenStore'

export const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1',
  timeout: 15000,
})

apiClient.interceptors.request.use((config) => {
  const token = tokenStore.getAccessToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// On a 401, try exactly one silent refresh-and-retry before giving up.
// Requests already targeting /auth/* are excluded to avoid refresh loops.
let refreshPromise = null

apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const { config, response } = error
    const isAuthEndpoint = config?.url?.startsWith('/auth/')

    if (response?.status !== 401 || isAuthEndpoint || config._retried) {
      return Promise.reject(error)
    }

    const refreshToken = tokenStore.getRefreshToken()
    if (!refreshToken) {
      return Promise.reject(error)
    }

    config._retried = true

    try {
      if (!refreshPromise) {
        refreshPromise = apiClient
          .post('/auth/refresh', { refresh_token: refreshToken })
          .finally(() => {
            refreshPromise = null
          })
      }
      const { data } = await refreshPromise
      tokenStore.setAccessToken(data.access_token)
      tokenStore.setRefreshToken(data.refresh_token)
      config.headers.Authorization = `Bearer ${data.access_token}`
      return apiClient(config)
    } catch (refreshError) {
      tokenStore.clear()
      return Promise.reject(refreshError)
    }
  }
)
