/**
 * Access tokens live in memory only (never touch storage) to limit XSS
 * exposure. The refresh token is persisted to localStorage so a page
 * reload can silently re-establish a session without forcing re-login.
 *
 * This is a pragmatic tradeoff for a client-rendered SPA without a backend
 * session/cookie layer; moving to httpOnly cookies for the refresh token
 * would be a stronger option for a production deployment (Phase 9 hardening).
 */
const REFRESH_KEY = 'movie-compass-refresh-token'

let accessToken = null

export const tokenStore = {
  getAccessToken: () => accessToken,
  setAccessToken: (token) => {
    accessToken = token
  },
  getRefreshToken: () => {
    try {
      return window.localStorage.getItem(REFRESH_KEY)
    } catch {
      return null
    }
  },
  setRefreshToken: (token) => {
    try {
      window.localStorage.setItem(REFRESH_KEY, token)
    } catch {
      // ignore — non-fatal if storage is unavailable
    }
  },
  clear: () => {
    accessToken = null
    try {
      window.localStorage.removeItem(REFRESH_KEY)
    } catch {
      // ignore
    }
  },
}
