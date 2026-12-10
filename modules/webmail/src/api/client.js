import axios from 'axios'
import { getToken, clearSession } from '@/utils/session'

export function resolveApiBase() {
  const override = typeof localStorage !== 'undefined' ? localStorage.getItem('api_base') : ''
  if (override && override.trim()) return override.trim().replace(/\/$/, '')
  const env = (import.meta.env?.VITE_API_BASE || '').trim().replace(/\/$/, '')
  if (env) return `${env}/webmail/api`
  return '/webmail/api'
}

const api = axios.create({
  baseURL: resolveApiBase(),
  headers: { 'Content-Type': 'application/json' },
  withCredentials: true,
  timeout: 45000,
})

export function setApiBase(url) {
  const clean = (url || '').trim().replace(/\/$/, '')
  if (!clean) localStorage.removeItem('api_base')
  else localStorage.setItem('api_base', clean)
  api.defaults.baseURL = resolveApiBase()
}

const UNSAFE_METHODS = new Set(['POST', 'PUT', 'PATCH', 'DELETE'])
let csrfToken = null

export function resetCsrfToken() {
  csrfToken = null
}

async function csrf() {
  if (csrfToken) return csrfToken
  const base = String(api.defaults.baseURL || '').replace(/\/$/, '')
  const response = await axios.get(`${base}/auth/csrf`, { withCredentials: true })
  csrfToken = response.data?.csrf_token || null
  return csrfToken
}

api.interceptors.request.use(async (config) => {
  const token = getToken()
  if (token && token !== 'session') {
    config.headers.Authorization = `Bearer ${token}`
  }
  const method = String(config.method || 'get').toUpperCase()
  if (UNSAFE_METHODS.has(method)) {
    try {
      const tokenValue = await csrf()
      if (tokenValue) config.headers['X-CSRFToken'] = tokenValue
    } catch {
      csrfToken = null
    }
  }
  return config
})

const AUTH_PATHS = ['/auth/login', '/auth/logout']
const LOGIN_PATH = import.meta.env.PROD ? '/webmail/login' : '/login'

api.interceptors.response.use(
  response => response,
  error => {
    const { config, response } = error
    const url = config?.url || ''
    const isAuthCall = AUTH_PATHS.some(path => url.includes(path))
    if (response?.status === 401 && !isAuthCall && !window.location.pathname.endsWith('/login')) {
      clearSession()
      window.location.href = LOGIN_PATH
    }
    return Promise.reject(error)
  }
)

export default api
