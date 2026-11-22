import { createContext, useContext, useMemo, useState } from 'react'

const AuthCtx = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem('user') || 'null')
    } catch {
      return null
    }
  })

  const value = useMemo(
    () => ({
      user,
      isAdmin: user?.role === 3,
      isWorker: user?.role === 2,
      isFamily: user?.role === 1,
      login(token, u) {
        localStorage.setItem('token', token)
        localStorage.setItem('user', JSON.stringify(u))
        setUser(u)
      },
      logout() {
        localStorage.removeItem('token')
        localStorage.removeItem('user')
        setUser(null)
      },
    }),
    [user],
  )

  return <AuthCtx.Provider value={value}>{children}</AuthCtx.Provider>
}

export function useAuth() {
  return useContext(AuthCtx)
}
