import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api',
  headers: { Accept: 'application/json' },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('portal_access')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

api.interceptors.response.use((response) => response, async (error) => {
  const request = error.config
  const refresh = localStorage.getItem('portal_refresh')
  if (error.response?.status === 401 && refresh && request && !request._retried && !request.url?.includes('/auth/token/')) {
    request._retried = true
    try {
      const { data } = await api.post('/auth/token/refresh/', { refresh })
      localStorage.setItem('portal_access', data.access)
      request.headers.Authorization = `Bearer ${data.access}`
      return api(request)
    } catch {
      localStorage.removeItem('portal_access')
      localStorage.removeItem('portal_refresh')
      localStorage.removeItem('portal_user')
      window.location.assign('/login')
    }
  }
  return Promise.reject(error)
})

export default api
