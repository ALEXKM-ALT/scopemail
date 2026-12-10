<template>
  <main class="min-h-screen min-h-[100dvh] bg-surface flex items-center justify-center px-4 py-10">
    <div class="w-full max-w-[420px]">
      <div class="bg-surface-container-lowest border border-outline-variant rounded-dialog px-6 py-8 sm:px-8">
        <div class="flex flex-col items-center text-center mb-6">
          <div class="flex items-center gap-3">
            <img :src="asset('logo.svg')" alt="" class="hidden sm:block w-11 h-11 rounded-lg" />
            <span class="text-brand text-[22px] leading-7 font-bold tracking-tight">ScopeMail</span>
          </div>
          <h1 class="mt-5 text-[20px] leading-7 font-semibold text-on-surface">Create your account</h1>
          <p class="mt-1 text-body-sm text-muted">Get started with your ScopeMail mailbox.</p>
        </div>

        <form @submit.prevent="handleRegister" novalidate>
          <div class="flex gap-2">
            <div class="flex-1">
              <label for="register-first" class="block text-label-md text-on-surface">First name</label>
              <input id="register-first" v-model="firstName" type="text" placeholder="First name" autocomplete="given-name"
                class="mt-1 h-10 w-full rounded-lg border border-outline-variant bg-surface-container-lowest px-3 text-body-md text-on-surface placeholder:text-muted/70 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20" />
            </div>
            <div class="flex-1">
              <label for="register-last" class="block text-label-md text-on-surface">Last name</label>
              <input id="register-last" v-model="lastName" type="text" placeholder="Last name" autocomplete="family-name"
                class="mt-1 h-10 w-full rounded-lg border border-outline-variant bg-surface-container-lowest px-3 text-body-md text-on-surface placeholder:text-muted/70 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20" />
            </div>
          </div>

          <div class="mt-3">
            <label for="register-email" class="block text-label-md text-on-surface">Email</label>
            <input id="register-email" v-model="email" type="email" placeholder="you@example.com" autocomplete="email"
              :aria-invalid="!!emailError" class="mt-1 h-10 w-full rounded-lg border bg-surface-container-lowest px-3 text-body-md text-on-surface placeholder:text-muted/70 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
              :class="emailError ? 'border-error' : 'border-outline-variant'" @input="emailError = ''" />
            <p v-if="emailError" class="mt-1 text-body-sm text-error" role="alert">{{ emailError }}</p>
          </div>

          <div class="mt-3">
            <label for="register-password" class="block text-label-md text-on-surface">Password</label>
            <div class="relative mt-1">
              <input id="register-password" v-model="password" :type="showPw ? 'text' : 'password'" placeholder="8+ characters" autocomplete="new-password"
                :aria-invalid="!!passwordError" class="h-10 w-full rounded-lg border bg-surface-container-lowest pl-3 pr-10 text-body-md text-on-surface placeholder:text-muted/70 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
                :class="passwordError ? 'border-error' : 'border-outline-variant'" @input="passwordError = ''" />
              <button type="button" class="absolute right-1 top-1/2 -translate-y-1/2 w-8 h-8 flex items-center justify-center rounded-md text-muted hover:text-on-surface hover:bg-surface-container" @click="showPw = !showPw" :aria-label="showPw ? 'Hide password' : 'Show password'">
                <MIcon :name="showPw ? 'visibility_off' : 'visibility'" :size="18" />
              </button>
            </div>
            <p v-if="passwordError" class="mt-1 text-body-sm text-error" role="alert">{{ passwordError }}</p>
          </div>

          <div v-if="error" class="mt-4 px-3 py-2.5 rounded-lg bg-error-container text-on-error-container text-body-sm flex items-start gap-2" role="alert">
            <MIcon name="error" :size="16" class="mt-0.5 shrink-0" />
            <span>{{ error }}</span>
          </div>

          <button type="submit" :disabled="loading"
            class="mt-5 h-10 w-full rounded-lg bg-primary text-white text-label-lg font-semibold hover:bg-primary-hover transition-colors disabled:opacity-60 disabled:cursor-not-allowed">
            {{ loading ? 'Creating…' : 'Create account' }}
          </button>
        </form>

        <p class="mt-5 text-center text-body-sm text-muted">
          Already have an account?
          <router-link to="/login" class="text-primary font-medium hover:underline underline-offset-2">Sign in</router-link>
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
import { useAuthStore } from '@/store/auth'
import { asset } from '@/utils/assets'

const router = useRouter()
const authStore = useAuthStore()

const firstName = ref('')
const lastName = ref('')
const email = ref('')
const password = ref('')
const showPw = ref(false)
const loading = ref(false)
const error = ref('')
const emailError = ref('')
const passwordError = ref('')

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/

async function handleRegister() {
  error.value = ''
  emailError.value = ''
  passwordError.value = ''
  const clean = email.value.trim().toLowerCase()
  let ok = true
  if (!EMAIL_RE.test(clean)) { emailError.value = 'Enter a valid email address.'; ok = false }
  if (password.value.length < 8) { passwordError.value = 'Password needs at least 8 characters.'; ok = false }
  if (!ok) return
  loading.value = true
  try {
    await api.post('/auth/register', {
      email: clean, password: password.value,
      first_name: firstName.value.trim(), last_name: lastName.value.trim(),
    })
    const res = await authStore.login(clean, password.value, true)
    loading.value = false
    if (res.success) router.replace('/')
    else router.replace('/login')
  } catch (e) {
    loading.value = false
    error.value = e.response?.data?.error || e.response?.data?.detail || 'Could not create the account. Try again.'
  }
}
</script>
