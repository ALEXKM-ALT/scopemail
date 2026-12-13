// Session storage facade.
// - Web/browser: same localStorage / sessionStorage behaviour as before.
// - Android (Capacitor): backed by Preferences (app-private) with an
//   in-memory sync cache so the router guard and request interceptor keep
//   working synchronously. Legacy localStorage values are migrated once.

import { Capacitor } from '@capacitor/core'

const isNative = Capacitor.isNativePlatform()

const PREFIX = 'spm_session_'
const cache = { token: null, user: null, refresh: null }
let initialized = false

function lsToken() {
  return localStorage.getItem('token') || sessionStorage.getItem('token') || null
}
function lsUser() {
  try {
    return JSON.parse(localStorage.getItem('user') || sessionStorage.getItem('user') || 'null')
  } catch { return null }
}
function lsRefresh() {
  return localStorage.getItem('refresh_token') || sessionStorage.getItem('refresh_token') || null
}

async function nativeGet(key) {
  const { Preferences } = await import('@capacitor/preferences')
  const { value } = await Preferences.get({ key: PREFIX + key })
  return value
}

async function nativeSet(key, value) {
  const { Preferences } = await import('@capacitor/preferences')
  await Preferences.set({ key: PREFIX + key, value: value == null ? '' : String(value) })
}

async function nativeRemove(key) {
  const { Preferences } = await import('@capacitor/preferences')
  await Preferences.remove({ key: PREFIX + key })
}

// Kick off a boot-time migration + cache warm. Safe to call before mount.
export async function initSession() {
  if (!isNative || initialized) return
  initialized = true
  try {
    const [t, u, r] = await Promise.all([nativeGet('token'), nativeGet('user'), nativeGet('refresh')])
    const legacyT = lsToken()
    if (t == null && legacyT) { await nativeSet('token', legacyT); }
    if (u == null && lsUser()) { await nativeSet('user', JSON.stringify(lsUser())) }
    if (r == null && lsRefresh()) { await nativeSet('refresh', lsRefresh()) }
    cache.token = t ?? legacyT
    cache.user = u ? JSON.parse(u) : (u !== null && u !== undefined ? lsUser() : lsUser())
    cache.refresh = r ?? lsRefresh()
  } catch { /* fall back to localStorage solely */ }
}

export function getToken() {
  if (isNative) return cache.token ?? lsToken()
  return lsToken()
}

export function getUser() {
  if (isNative) return cache.user ?? lsUser()
  return lsUser()
}

export function getRefreshToken() {
  if (isNative) return cache.refresh ?? lsRefresh()
  return lsRefresh()
}

export function setSession({ token, user, refreshToken, remember }) {
  const storage = remember ? localStorage : sessionStorage
  const other = remember ? sessionStorage : localStorage
  other.removeItem('token')
  other.removeItem('user')
  other.removeItem('refresh_token')
  storage.setItem('token', token)
  storage.setItem('user', JSON.stringify(user))
  if (refreshToken) storage.setItem('refresh_token', refreshToken)
  cache.token = token
  cache.user = user
  cache.refresh = refreshToken || null
  if (isNative) {
    nativeSet('token', token).catch(() => {})
    nativeSet('user', JSON.stringify(user)).catch(() => {})
    if (refreshToken) nativeSet('refresh', refreshToken).catch(() => {})
  }
}

export function updateCachedUser(user) {
  cache.user = user
  writeLocalUser(user)
  if (isNative) nativeSet('user', JSON.stringify(user)).catch(() => {})
}

function writeLocalUser(user) {
  const storage = localStorage.getItem('token') ? localStorage : sessionStorage
  storage.setItem('user', JSON.stringify(user))
}

export function clearSession() {
  localStorage.removeItem('token')
  localStorage.removeItem('user')
  localStorage.removeItem('refresh_token')
  sessionStorage.removeItem('token')
  sessionStorage.removeItem('user')
  sessionStorage.removeItem('refresh_token')
  cache.token = null
  cache.user = null
  cache.refresh = null
  if (isNative) {
    nativeRemove('token').catch(() => {})
    nativeRemove('user').catch(() => {})
    nativeRemove('refresh').catch(() => {})
  }
  dispatchAuthEvent('logout')
}

export async function refreshAuth() {
  const refreshToken = cache.refresh ?? getRefreshToken()
  if (!refreshToken) return { success: false }
  const override = typeof localStorage !== 'undefined' ? localStorage.getItem('api_base') : ''
  const base = (override && override.trim() ? override.trim().replace(/\/$/, '') : '') ||
    (import.meta.env?.VITE_API_BASE || '').trim().replace(/\/$/, '') + '/api/v1' || '/api/v1'
  const response = { success: false, token: null, refresh_token: null }
  try {
    const res = await fetch(`${base}/auth/refresh`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh_token: refreshToken }),
      signal: AbortSignal.timeout(12000),
    })
    if (res.ok) {
      const data = await res.json()
      const newToken = data.token || data.access
      const newRefresh = data.refresh_token || refreshToken
      if (newToken) {
        const userObj = cache.user ?? getUser()
        const storage = localStorage.getItem('token') ? localStorage : sessionStorage
        storage.setItem('token', newToken)
        if (userObj) storage.setItem('user', JSON.stringify(userObj))
        storage.setItem('refresh_token', newRefresh)
        cache.token = newToken
        cache.refresh = newRefresh
        response.success = true
        response.token = newToken
        response.refresh_token = newRefresh
        dispatchAuthEvent('token_refresh', newToken)
      }
    }
  } catch {
    response.success = false
  }
  return response
}

const AUTH_EVENT = 'scopemail:auth'
function dispatchAuthEvent(type, detail = {}) {
  if (typeof window !== 'undefined') {
    window.dispatchEvent(new CustomEvent(AUTH_EVENT, { detail: { type, ...detail } }))
  }
}
export function onAuthEvent(cb) {
  if (typeof window !== 'undefined') {
    window.addEventListener(AUTH_EVENT, (e) => cb(e.detail))
  }
}