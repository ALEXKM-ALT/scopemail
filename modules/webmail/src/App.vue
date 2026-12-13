<template>
  <div v-if="!online" class="offline-banner" role="status">
    <span class="offline-dot"></span>
    You are offline — cached messages stay readable. New mail syncs on reconnect.
  </div>
  <router-view v-slot="{ Component }">
    <transition name="page" mode="out-in">
      <component :is="Component" />
    </transition>
  </router-view>
</template>

<script setup>
import { onMounted, onUnmounted, ref, watch } from 'vue'
import { usePrefs } from '@/store/prefs'
import { applyStatusBar, isNative } from '@/utils/native'

// Render from cache when offline instead of a blank page.
const online = ref(typeof navigator === 'undefined' ? true : navigator.onLine)
const goOnline = () => { online.value = true }
const goOffline = () => { online.value = false }

onMounted(() => {
  window.addEventListener('online', goOnline)
  window.addEventListener('offline', goOffline)
})

onUnmounted(() => {
  window.removeEventListener('online', goOnline)
  window.removeEventListener('offline', goOffline)
})

if (isNative) {
  try {
    const stored = JSON.parse(localStorage.getItem('scopemail_prefs_v1') || '{}')
    applyStatusBar(stored.theme || 'light')
  } catch { /* ignore */ }
  const { prefs } = usePrefs()
  watch(
    () => prefs.value.theme,
    (theme) => applyStatusBar(theme)
  )
}
</script>

<style scoped>
.offline-banner {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 8px 16px;
  font-size: 13px;
  font-weight: 500;
  color: #92400e;
  background: #fef3c7;
  border-bottom: 1px solid #fcd34d;
}
.offline-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #d97706;
  flex-shrink: 0;
}
</style>