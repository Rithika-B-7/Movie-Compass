import { createContext, useContext, useMemo, useState } from 'react'

/**
 * Auth state scaffold. Real login/register/refresh wiring against the
 * FastAPI JWT endpoints lands in Phase 2 (Authentication & Database).
 * The shape is defined now so components built in this phase (Navbar,
 * ProtectedRoute, etc.) have a stable contract to build against.
 */
const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [accessToken, setAccessToken] = useState(null)

  const value = useMemo(
    () => ({
      user,
      accessToken,
      isAuthenticated: Boolean(accessToken),
      login: async () => {
        throw new Error('login() will be implemented in Phase 2')
      },
      logout: () => {
        setUser(null)
        setAccessToken(null)
      },
    }),
    [user, accessToken]
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within an AuthProvider')
  return ctx
}
