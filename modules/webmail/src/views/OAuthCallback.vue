<template>
  <main class="min-h-screen min-h-[100dvh] bg-surface flex items-center justify-center px-4">
    <div class="w-full max-w-[400px] bg-surface-container-lowest border border-outline-variant rounded-dialog px-6 py-8 text-center">
      <div class="w-10 h-10 mx-auto rounded-full bg-primary-tint flex items-center justify-center mb-4">
        <MIcon :name="icon" :size="20" class="text-primary" :class="{ 'animate-spin': status === 'working' }" />
      </div>
      <p class="text-headline-sm text-on-surface mb-1">{{ title }}</p>
      <p class="text-body-sm text-muted">{{ message }}</p>
      <button v-if="status === 'error'" class="mt-5 h-9 px-3 rounded-lg bg-primary text-white text-label-md hover:bg-primary-hover transition-colors" type="button" @click="router.push('/accounts')">
        Back to accounts
      </button>
    </div>
  </main>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import MIcon from '@/components/MIcon.vue'
import { gatewayApi } from '@/api/gatewayApi'
import { useAccountsStore } from '@/store/accounts'

const route = useRoute()
const router = useRouter()
const accountsStore = useAccountsStore()

const status = ref('working')
const icon = ref('sync')
const title = ref('Finishing sign-in…')
const message = ref('Exchanging the authorization code with the provider.')

onMounted(async () => {
  const code = route.query.code
  const state = route.query.state || ''
  const provider = sessionStorage.getItem('oauth_provider') || 'gmail'
  const email = sessionStorage.getItem('oauth_email') || ''
  if (!code) {
    status.value = 'error'
    icon.value = 'error'
    title.value = 'Sign-in cancelled'
    message.value = 'No authorization code was returned.'
    return
  }
  try {
    await gatewayApi.oauthCallback(provider, {
      code, state, email, label: email ? email.split('@')[0] : provider
    })
    sessionStorage.removeItem('oauth_provider')
    sessionStorage.removeItem('oauth_email')
    await accountsStore.loadAccounts()
    status.value = 'done'
    icon.value = 'check_circle'
    title.value = 'Account connected'
    message.value = 'Taking you to your inbox…'
    setTimeout(() => router.push('/'), 900)
  } catch (e) {
    status.value = 'error'
    icon.value = 'error'
    title.value = 'Could not connect'
    message.value = e.response?.data?.detail || e.response?.data?.error || 'Sign-in failed'
  }
})
</script>
