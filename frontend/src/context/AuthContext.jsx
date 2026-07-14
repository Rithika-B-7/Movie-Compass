import { createContext, useContext, useEffect, useMemo, useState } from 'react'
import { authService } from '../services/authService'

const AuthContext = createContext(null)

function extractErrorMessage(error, fallback) {
  return error?.response?.data?.detail || fallback
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [isBootstrapping, setIsBootstrapping] = useState(true)

  // On first load, try to silently restore a session from a persisted
  // refresh token so a page reload doesn't force a re-login.
  useEffect(() => {
    let cancelled = false
    authService
      .restoreSession()
      .then((restoredUser) => {
        if (!cancelled) setUser(restoredUser)
      })
      .finally(() => {
        if (!cancelled) setIsBootstrapping(false)
      })
    return () => {
      cancelled = true
    }
  }, [])

  const value = useMemo(
    () => ({
      user,
      isAuthenticated: Boolean(user),
      isBootstrapping,

      async login({ email, password }) {
        try {
          const loggedInUser = await authService.login({ email, password })
          setUser(loggedInUser)
          return { success: true }
        } catch (error) {
          return {
            success: false,
            error: extractErrorMessage(error, 'Incorrect email or password.'),
          }
        }
      },

      async register({ fullName, email, password }) {
        try {
          const newUser = await authService.register({ fullName, email, password })
          setUser(newUser)
          return { success: true }
        } catch (error) {
          return {
            success: false,
            error: extractErrorMessage(error, 'Could not create your account.'),
          }
        }
      },

      async updateProfile(payload) {
        const updatedUser = await authService.updateProfile(payload)
        setUser(updatedUser)
        return updatedUser
      },

      logout() {
        authService.logout()
        setUser(null)
      },
    }),
    [user, isBootstrapping]
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within an AuthProvider')
  return ctx
}
