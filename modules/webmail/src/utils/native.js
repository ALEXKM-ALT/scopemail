import { Capacitor } from '@capacitor/core'

export const isNative = Capacitor.isNativePlatform()

let _haptics = null
async function loadHaptics() {
  if (!isNative) return null
  if (!_haptics) _haptics = (await import('@capacitor/haptics')).Haptics
  return _haptics
}

export async function tap() {
  const h = await loadHaptics()
  if (!h) return
  try { await h.impact({ style: 'LIGHT' }) } catch { /* ignore */ }
}

export async function successHaptic() {
  const h = await loadHaptics()
  if (!h) return
  try { await h.notification({ type: 'SUCCESS' }) } catch { /* ignore */ }
}

export async function errorHaptic() {
  const h = await loadHaptics()
  if (!h) return
  try { await h.notification({ type: 'ERROR' }) } catch { /* ignore */ }
}

// Sync the Android status bar style with the in-app theme.
// Light theme -> dark icons, dark theme -> light icons.
export async function applyStatusBar(theme) {
  if (!isNative) return
  try {
    const { StatusBar, Style } = await import('@capacitor/status-bar')
    await StatusBar.setStyle({ style: theme === 'dark' ? Style.Light : Style.Dark })
  } catch { /* ignore */ }
}

// Handle the Android system back button with SPA-aware navigation:
// go back through the in-app history, otherwise background the app.
export function initBackButton(router) {
  if (!isNative) return () => {}
  let pressed = false
  const off = AppListener(({ canGoBack }) => {
    const st = window.history.state
    if (st && st.back && canGoBack) {
      window.history.back()
      return
    }
    // Double-press to exit/background guard: allow single press to minimize.
    pressed = true
    setTimeout(() => { pressed = false }, 400)
    if (window.history.state && window.history.state.back) {
      window.history.back()
      return
    }
    minimize()
  })
  return off
}

function AppListener(cb) {
  let off = () => {}
  import('@capacitor/app').then(({ App }) => {
    App.addListener('backButton', cb).then((h) => { off = () => h.remove() })
  }).catch(() => {})
  return () => off()
}

function minimize() {
  import('@capacitor/app').then(({ App }) => App.minimizeApp()).catch(() => {})
}

export { Capacitor }