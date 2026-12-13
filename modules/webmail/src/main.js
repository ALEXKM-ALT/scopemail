import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import './assets/base.css'
import '@/store/prefs'
import { initSession } from './utils/session'
import { applyStatusBar, initBackButton, isNative } from './utils/native'

async function bootstrap() {
  await initSession()

  if (isNative) {
    const stored = (() => { try { return JSON.parse(localStorage.getItem('scopemail_prefs_v1') || '{}') } catch { return {} } })()
    applyStatusBar(stored.theme || 'light')
    initBackButton(router)
    registerPush()
  }

  createApp(App)
    .use(createPinia())
    .use(router)
    .mount('#app')
}

async function registerPush() {
  try {
    const { PushNotifications } = await import('@capacitor/push-notifications')
    const perm = await PushNotifications.requestPermissions()
    if (perm.receive !== 'granted') return
    PushNotifications.register()

    PushNotifications.addListener('registration', async ({ value }) => {
      try {
        localStorage.setItem('scopemail_push_token', value)
      } catch { /* ignore */ }
    })

    PushNotifications.addListener('registrationError', (err) => {
      console.warn('Push registration failed:', err?.error || err?.message || err)
    })

    PushNotifications.addListener('pushNotificationReceived', ({ notification }) => {
      console.log('Push received:', notification?.title)
    })

    PushNotifications.addListener('pushNotificationActionPerformed', ({ notification }) => {
      const data = notification?.data || {}
      const link = data?.link || data?.url
      if (link && router) router.push(link)
    })
  } catch { /* not available (web / missing google-services.json) */ }
}

bootstrap()