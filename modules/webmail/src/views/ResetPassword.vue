<template>
  <main class="min-h-screen min-h-[100dvh] bg-surface flex items-center justify-center px-4 py-10">
    <div class="w-full max-w-[400px]">
      <button class="mb-3 w-9 h-9 rounded-md flex items-center justify-center text-muted hover:text-on-surface hover:bg-surface-container transition-colors" type="button" @click="router.back()" aria-label="Back">
        <MIcon name="arrow_back" :size="20"/>
      </button>

      <div class="bg-surface-container-lowest border border-outline-variant rounded-dialog px-6 py-8 sm:px-8">
        <div class="flex flex-col items-center text-center mb-6">
          <div class="flex items-center gap-3">
            <img :src="asset('logo.svg')" alt="" class="hidden sm:block w-11 h-11 rounded-lg" />
            <span class="text-brand text-[22px] leading-7 font-bold tracking-tight">ScopeMail</span>
          </div>
          <h1 class="mt-5 text-[20px] leading-7 font-semibold text-on-surface">Reset password</h1>
          <p class="mt-1 text-body-sm text-muted">Choose a new password for your account.</p>
        </div>

        <form @submit.prevent="reset" novalidate>
          <div v-if="!token" class="mb-4 px-3 py-2.5 rounded-lg bg-error-container text-on-error-container text-body-sm" role="alert">
            No reset token found. Please use the link from your email.
          </div>

          <div>
            <label for="reset-password" class="block text-label-md text-on-surface">New password</label>
            <input id="reset-password" v-model="password" type="password" placeholder="At least 8 characters" autocomplete="new-password"
              class="mt-1 h-10 w-full rounded-lg border border-outline-variant bg-surface-container-lowest px-3 text-body-md text-on-surface placeholder:text-muted/70 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20" />
          </div>

          <div class="mt-3">
            <label for="reset-confirm" class="block text-label-md text-on-surface">Confirm password</label>
            <input id="reset-confirm" v-model="confirmPassword" type="password" placeholder="Repeat your new password" autocomplete="new-password"
              class="mt-1 h-10 w-full rounded-lg border border-outline-variant bg-surface-container-lowest px-3 text-body-md text-on-surface placeholder:text-muted/70 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20" />
          </div>

          <div v-if="msg" class="mt-4 px-3 py-2.5 rounded-lg text-body-sm border" :class="ok ? 'bg-success-tint text-success-text border-success/20' : 'bg-error-container text-on-error-container border-error/20'" role="status">{{ msg }}</div>

          <button type="submit" :disabled="saving || !token || !password || !confirmPassword"
            class="mt-5 h-10 w-full rounded-lg bg-primary text-white text-label-lg font-semibold hover:bg-primary-hover transition-colors disabled:opacity-60 disabled:cursor-not-allowed">
            {{ saving ? 'Resetting…' : 'Reset password' }}
          </button>

          <p v-if="ok" class="mt-3 text-center text-body-sm text-muted">Redirecting to sign in…</p>
        </form>
      </div>
    </div>
  </main>
</template>

<script setup>
import MIcon from '@/components/MIcon.vue'
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import api from '@/api/client'
import { asset } from '@/utils/assets'

const router = useRouter()
const route = useRoute()
const token = ref('')
const password = ref('')
const confirmPassword = ref('')
const saving = ref(false)
const msg = ref('')
const ok = ref(false)

onMounted(() => {
  token.value = route.query.token || route.params.token || ''
})

async function reset() {
  msg.value = ''
  ok.value = false
  if (password.value.length < 8) {
    msg.value = 'Password must be at least 8 characters.'
    return
  }
  if (password.value !== confirmPassword.value) {
    msg.value = 'Passwords do not match.'
    return
  }
  saving.value = true
  try {
    await api.post('/auth/reset-password', { token: token.value, password: password.value })
    ok.value = true
    msg.value = 'Password reset successful!'
    setTimeout(() => router.push('/login'), 2000)
  } catch (e) {
    msg.value = e.response?.data?.detail || e.response?.data?.error || 'Reset failed — the link may have expired.'
  } finally {
    saving.value = false
  }
}
</script>
