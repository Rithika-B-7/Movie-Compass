import { apiClient } from './apiClient'
import { tokenStore } from './tokenStore'

async function applyTokens(tokens) {
  tokenStore.setAccessToken(tokens.access_token)
  tokenStore.setRefreshToken(tokens.refresh_token)
}

export const authService = {
  async register({ fullName, email, password }) {
    const { data } = await apiClient.post('/auth/register', {
      full_name: fullName,
      email,
      password,
    })
    await applyTokens(data)
    return authService.fetchMe()
  },

  async login({ email, password }) {
    const { data } = await apiClient.post('/auth/login', { email, password })
    await applyTokens(data)
    return authService.fetchMe()
  },

  async fetchMe() {
    const { data } = await apiClient.get('/auth/me')
    return data
  },

  async updateProfile(payload) {
    const { data } = await apiClient.patch('/users/me', payload)
    return data
  },

  async getDashboard() {
    const { data } = await apiClient.get('/users/me/dashboard')
    return data
  },

  async getMyRatings() {
    const { data } = await apiClient.get('/users/me/ratings')
    return data
  },

  /** Attempts to restore a session from a persisted refresh token. */
  async restoreSession() {
    const refreshToken = tokenStore.getRefreshToken()
    if (!refreshToken) return null

    try {
      const { data } = await apiClient.post('/auth/refresh', {
        refresh_token: refreshToken,
      })
      await applyTokens(data)
      return authService.fetchMe()
    } catch {
      tokenStore.clear()
      return null
    }
  },

  logout() {
    tokenStore.clear()
  },
}
