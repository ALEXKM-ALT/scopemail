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
          <h1 class="mt-5 text-[20px] leading-7 font-semibold text-on-surface">Forgot password?</h1>
          <p class="mt-1 text-body-sm text-muted">Enter your account email and we'll send a reset link.</p>
        </div>

        <form @submit.prevent="send" novalidate>
          <label for="forgot-email" class="block text-label-md text-on-surface">Email</label>
          <input id="forgot-email" v-model="email" type="email" placeholder="you@example.com" autocomplete="email"
            class="mt-1 h-10 w-full rounded-lg border border-outline-variant bg-surface-container-lowest px-3 text-body-md text-on-surface placeholder:text-muted/70 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20" />

          <div v-if="msg" class="mt-4 px-3 py-2.5 rounded-lg text-body-sm border" :class="ok ? 'bg-success-tint text-success-text border-success/20' : 'bg-error-container text-on-error-container border-error/20'" role="status">{{ msg }}</div>

          <button type="submit" :disabled="sending || !email.trim()"
            class="mt-5 h-10 w-full rounded-lg bg-primary text-white text-label-lg font-semibold hover:bg-primary-hover transition-colors disabled:opacity-60 disabled:cursor-not-allowed">
            {{ sending ? 'Sending…' : 'Send reset link' }}
          </button>
        </form>

        <p class="mt-5 text-center text-body-sm text-muted">
          Remembered it? <router-link to="/login" class="text-primary font-medium hover:underline underline-offset-2">Sign in</router-link>
        </p>
      </div>
    </div>
  </main>
</template>

<script setup>
import MIcon from '@/components/MIcon.vue'
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/api/client'
import { asset } from '@/utils/assets'

const router = useRouter()
const email = ref('')
const sending = ref(false)
const msg = ref('')
const ok = ref(false)

async function send() {
  msg.value = ''
  ok.value = false
  if (!email.value.trim()) return
  sending.value = true
  try {
    await api.post('/auth/forgot-password', { email: email.value.trim().toLowerCase() })
    ok.value = true
    msg.value = 'If an account exists, a reset link is on its way — check your inbox.'
  } catch {
    msg.value = 'Could not send the reset link. Try again.'
  } finally {
    sending.value = false
  }
}
</script>
