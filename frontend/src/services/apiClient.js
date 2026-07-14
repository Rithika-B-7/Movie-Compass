import axios from 'axios'

export const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1',
  timeout: 15000,
})

// Attaches the access token once auth (Phase 2) is wired up.
apiClient.interceptors.request.use((config) => {
  const token = sessionStorage.getItem('movie-compass-access-token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    // Centralized error normalization — expanded in later phases
    // (token refresh on 401, toast notifications, etc.)
    return Promise.reject(error)
  }
)
