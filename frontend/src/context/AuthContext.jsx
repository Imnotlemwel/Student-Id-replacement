import { createContext, useContext, useEffect, useMemo, useState } from 'react'
import api from '../services/api.js'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try { return JSON.parse(localStorage.getItem('portal_user')) } catch { return null }
  })
  const [loading, setLoading] = useState(true)
  useEffect(() => { setLoading(false) }, [])

  async function signIn(username, password) {
    const { data } = await api.post('/auth/token/', { username, password })
    localStorage.setItem('portal_access', data.access)
    localStorage.setItem('portal_refresh', data.refresh)
    localStorage.setItem('portal_user', JSON.stringify(data.user))
    setUser(data.user)
    return data.user
  }

  async function register(values) {
    return (await api.post('/auth/register/', values)).data
  }

  function signOut() {
    localStorage.removeItem('portal_access')
    localStorage.removeItem('portal_refresh')
    localStorage.removeItem('portal_user')
    setUser(null)
  }

  function updateUserProfile(profile) {
    const updated = { ...user, ...profile, name: profile.name || user.name }
    localStorage.setItem('portal_user', JSON.stringify(updated))
    setUser(updated)
  }

  const value = useMemo(() => ({ user, loading, signIn, signOut, register, updateUserProfile }), [user, loading])
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() { return useContext(AuthContext) }
