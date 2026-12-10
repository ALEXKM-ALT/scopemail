import { defineStore } from 'pinia'
import { ref, computed, onMounted } from 'vue'
import api, { resetCsrfToken } from '@/api/client'
import { getToken, getUser, setSession, clearSession, updateCachedUser, onAuthEvent } from '@/utils/session'

function parseAuthError(error, fallback = 'Login failed') {
  const status = error.response?.status
  const data = error.response?.data || {}
  if (!error.response) return 'Cannot reach the server. Check your connection.'
  if (status === 429) return 'Too many attempts. Please wait a minute and try again.'
  if (data.code === 'account_disabled') return 'This account has been disabled. Contact your administrator.'
  if (data.code === 'invalid_code') return 'Incorrect 2FA code. Try again.'
  return data.error || data.detail || fallback
}

export const useAuthStore = defineStore('auth', () => {
  const token = ref(getToken())
  const user = ref(getUser())

  const isAuthenticated = computed(() => !!token.value)
  const email = computed(() => user.value?.email || (user.value?.user?.email) || '')

  async function login(emailInput, password, remember = true) {
    const cleanEmail = String(emailInput || '').trim().toLowerCase()
    try {
      const response = await api.post('/auth/login', { email: cleanEmail, password })
      if (response.status === 202 || response.data?.requires_2fa) {
        return { success: false, requires2fa: true, tempToken: response.data.temp_token }
      }
      const data = response.data
      token.value = data.token
      user.value = data.user
      resetCsrfToken()
      setSession({ token: data.token, user: data.user, refreshToken: data.refresh_token, remember })
      return { success: true }
    } catch (error) {
      const err = parseAuthError(error, 'Incorrect email or password. Try again.')
      return { success: false, error: err }
    }
  }

  async function complete2fa(tempToken, code, remember = true) {
    try {
      const response = await api.post('/auth/2fa/complete', {
        temp_token: tempToken,
        code: String(code || '').trim(),
      })
      const data = response.data
      token.value = data.token
      user.value = data.user
      resetCsrfToken()
      setSession({ token: data.token, user: data.user, refreshToken: data.refresh_token, remember })
      return { success: true }
    } catch (error) {
      return { success: false, error: parseAuthError(error, 'Incorrect 2FA code. Try again.') }
    }
  }

  async function fetchProfile() {
    try {
      const response = await api.get('/account/me')
      user.value = response.data
      updateCachedUser(response.data)
      return { success: true }
    } catch (error) {
      return { success: false, error: error.response?.data?.error || error.response?.data?.detail || 'Failed to fetch profile' }
    }
  }

  async function logout() {
    try {
      await api.post('/auth/logout')
    } catch {
      token.value = null
    }
    resetCsrfToken()
    token.value = null
    user.value = null
    clearSession()
  }

  onMounted(() => {
    if (typeof window !== 'undefined') {
      onAuthEvent((detail) => {
        if (detail.type === 'token_refresh' && typeof detail.token === 'string') {
          token.value = detail.token
        } else if (detail.type === 'logout') {
          token.value = null
          user.value = null
        }
      })
    }
  })

  return { token, user, isAuthenticated, email, login, complete2fa, fetchProfile, logout }
})