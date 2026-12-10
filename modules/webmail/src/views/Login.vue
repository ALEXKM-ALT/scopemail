<template>
  <main class="login-backdrop min-h-[100dvh] bg-surface flex items-center justify-center px-4 py-10">
    <div class="w-full max-w-[400px]">
      <div class="bg-surface-container-lowest border border-outline-variant rounded-dialog px-6 py-8 sm:px-8 shadow-[0_1px_2px_rgba(15,43,91,0.04)]">
        <div class="flex flex-col items-center text-center mb-6">
          <div class="flex items-center gap-3">
            <img :src="asset('logo.svg')" alt="" class="w-11 h-11 rounded-[12px]" />
            <span class="text-brand text-[22px] leading-7 tracking-tight"><span class="font-bold">Scope</span><span class="font-medium text-primary">Mail</span></span>
          </div>
          <h1 class="mt-5 text-[20px] leading-7 font-semibold text-on-surface">Welcome back</h1>
          <p class="mt-1 text-body-sm text-muted">Sign in to your account</p>
        </div>

        <div v-if="demo.enabled" class="mb-5 rounded-lg border border-primary/20 bg-primary-tint px-3.5 py-3">
          <div class="flex items-start gap-2.5">
            <MIcon name="science" :size="18" class="mt-0.5 shrink-0 text-primary" />
            <div class="min-w-0 flex-1 text-left">
              <p class="text-label-md font-semibold text-primary">Preview mailbox</p>
              <p class="mt-0.5 text-body-sm leading-5 text-on-surface-variant">Sample mail is ready in the demo account. Credentials are filled in for you.</p>
              <button type="button" class="mt-2 text-label-md font-semibold text-primary hover:underline" @click="useDemo">
                Use demo account
              </button>
            </div>
          </div>
        </div>

        <div v-if="step === 'password'">
          <form @submit.prevent="handleLogin" novalidate>
            <div>
              <label for="webmail-email" class="block text-label-md text-on-surface">Email</label>
              <input
                id="webmail-email"
                ref="emailInput"
                v-model="email"
                type="email"
                placeholder="you@example.com"
                autocomplete="email"
                :aria-invalid="!!emailError"
                :aria-describedby="emailError ? 'webmail-email-error' : undefined"
                class="mt-1 h-10 w-full rounded-lg border bg-surface-container-lowest px-3 text-body-md text-on-surface placeholder:text-muted/70 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
                :class="emailError ? 'border-error' : 'border-outline-variant'"
                @input="clearErrors"
              />
              <p v-if="emailError" id="webmail-email-error" class="mt-1 text-body-sm text-error" role="alert">{{ emailError }}</p>
            </div>

            <div class="mt-3">
              <label for="webmail-password" class="block text-label-md text-on-surface">Password</label>
              <div class="relative mt-1">
                <input
                  id="webmail-password"
                  v-model="password"
                  :type="showPassword ? 'text' : 'password'"
                  placeholder="Enter your password"
                  autocomplete="current-password"
                  :aria-invalid="!!passwordError"
                  :aria-describedby="passwordError ? 'webmail-password-error' : undefined"
                  class="h-10 w-full rounded-lg border bg-surface-container-lowest pl-3 pr-10 text-body-md text-on-surface placeholder:text-muted/70 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
                  :class="passwordError ? 'border-error' : 'border-outline-variant'"
                  @input="clearErrors"
                  @keyup="detectCaps"
                  @keydown="capsOn = false"
                />
                <button
                  type="button"
                  class="absolute right-1 top-1/2 -translate-y-1/2 w-8 h-8 flex items-center justify-center rounded-md text-muted hover:text-on-surface hover:bg-surface-container"
                  :aria-label="showPassword ? 'Hide password' : 'Show password'"
                  @click="showPassword = !showPassword"
                >
                  <MIcon :name="showPassword ? 'visibility_off' : 'visibility'" :size="18" />
                </button>
              </div>
              <p v-if="passwordError" id="webmail-password-error" class="mt-1 text-body-sm text-error" role="alert">{{ passwordError }}</p>
              <p v-else-if="capsOn" class="mt-1 text-body-sm text-warning-text" role="status">Caps Lock is on</p>
            </div>

            <div class="mt-4 flex items-center justify-between">
              <label class="flex items-center gap-2 cursor-pointer select-none">
                <input v-model="remember" type="checkbox" class="w-4 h-4 rounded accent-primary" />
                <span class="text-body-sm text-on-surface">Remember me</span>
              </label>
            </div>

            <div v-if="error" class="mt-4 px-3 py-2.5 rounded-lg bg-error-container text-on-error-container text-body-sm flex items-start gap-2" role="alert">
              <MIcon name="error" :size="16" class="mt-0.5 shrink-0" />
              <span>{{ error }}</span>
            </div>

            <button
              type="submit"
              :disabled="loading || !canSubmit"
              class="mt-5 h-10 w-full rounded-lg bg-primary text-white text-label-lg font-semibold hover:bg-primary-hover active:scale-[0.99] transition-colors disabled:opacity-60 disabled:cursor-not-allowed flex items-center justify-center gap-2"
            >
              <MIcon v-if="loading" name="sync" :size="18" class="animate-spin" />
              <span>{{ loading ? 'Signing in…' : 'Sign in' }}</span>
            </button>
          </form>

          <p class="mt-5 text-center text-body-sm text-muted">
            Mailbox access is managed by your administrator.
          </p>
        </div>

        <div v-else>
          <p class="text-center text-body-sm text-muted">
            Enter the 6-digit code for
            <strong class="block text-on-surface">{{ maskedEmail }}</strong>
          </p>
          <form class="mt-5" @submit.prevent="handle2fa" novalidate>
            <label for="webmail-code" class="block text-label-md text-on-surface">Verification code</label>
            <input
              id="webmail-code"
              ref="codeInput"
              v-model="twofaCode"
              type="text"
              inputmode="numeric"
              autocomplete="one-time-code"
              placeholder="000000"
              maxlength="6"
              class="mt-1 h-12 w-full rounded-lg border border-outline-variant bg-surface-container-lowest text-center text-[22px] font-semibold tracking-[0.35em] text-on-surface placeholder:text-muted/40 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
              @input="onCodeInput"
            />
            <p v-if="codeError" class="mt-1 text-body-sm text-error" role="alert">{{ codeError }}</p>
            <div v-if="error" class="mt-4 px-3 py-2.5 rounded-lg bg-error-container text-on-error-container text-body-sm" role="alert">{{ error }}</div>
            <button
              type="submit"
              :disabled="loading || twofaCode.replace(/\D/g, '').length !== 6"
              class="mt-5 h-10 w-full rounded-lg bg-primary text-white text-label-lg font-semibold hover:bg-primary-hover transition-colors disabled:opacity-60"
            >
              {{ loading ? 'Verifying…' : 'Verify and sign in' }}
            </button>
            <button type="button" class="mt-3 w-full h-9 rounded-lg text-body-sm text-primary hover:bg-primary-subtle" @click="backToPassword">
              Back to password
            </button>
          </form>
        </div>
      </div>
    </div>
  </main>
</template>

<script setup>
import MIcon from '@/components/MIcon.vue'
import { ref, computed, nextTick, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/store/auth'
import api from '@/api/client'
import { asset } from '@/utils/assets'
import { clearSession } from '@/utils/session'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

const email = ref('')
const password = ref('')
const demo = ref({ enabled: false, email: '', password: '' })
const showPassword = ref(false)
const remember = ref(true)
const loading = ref(false)
const error = ref(route.query.timeout_minutes ? 'Your session expired. Sign in again.' : '')
const emailError = ref('')
const passwordError = ref('')
const capsOn = ref(false)

const step = ref('password')
const twofaCode = ref('')
const codeError = ref('')
const tempToken = ref('')

const emailInput = ref(null)
const codeInput = ref(null)

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/
const maskedEmail = computed(() => email.value.trim().toLowerCase() || 'your account')
const canSubmit = computed(() => email.value.trim().length > 0 && password.value.length > 0)

function clearErrors() {
  error.value = ''
  emailError.value = ''
  passwordError.value = ''
}

function detectCaps(e) {
  if (e.getModifierState) capsOn.value = e.getModifierState('CapsLock')
}

function validate() {
  clearErrors()
  let ok = true
  const clean = email.value.trim().toLowerCase()
  if (!clean) { emailError.value = 'Enter your email address.'; ok = false }
  else if (!EMAIL_RE.test(clean)) { emailError.value = 'That email address doesn’t look right.'; ok = false }
  if (!password.value) { passwordError.value = 'Enter your password.'; ok = false }
  if (!ok) error.value = 'Please fix the highlighted fields.'
  return ok
}

async function handleLogin() {
  if (loading.value) return
  if (!validate()) return
  error.value = ''
  loading.value = true
  const cleanEmail = email.value.trim().toLowerCase()
  const result = await authStore.login(cleanEmail, password.value, remember.value)
  loading.value = false
  if (result.success) {
    email.value = cleanEmail
    router.push('/')
  } else if (result.requires2fa) {
    tempToken.value = result.tempToken
    twofaCode.value = ''
    step.value = '2fa'
    error.value = ''
    await nextTick()
    codeInput.value?.focus()
  } else {
    error.value = result.error
  }
}

function onCodeInput() {
  codeError.value = ''
  error.value = ''
  twofaCode.value = twofaCode.value.replace(/\D/g, '').slice(0, 6)
  if (twofaCode.value.length === 6) handle2fa()
}

async function handle2fa() {
  const code = twofaCode.value.replace(/\D/g, '')
  if (code.length !== 6) { codeError.value = 'Enter the 6-digit code.'; return }
  loading.value = true
  error.value = ''
  const result = await authStore.complete2fa(tempToken.value, code, remember.value)
  loading.value = false
  if (result.success) router.push('/')
  else error.value = result.error
}

function backToPassword() {
  step.value = 'password'
  twofaCode.value = ''
  tempToken.value = ''
  error.value = ''
  codeError.value = ''
  nextTick(() => emailInput.value?.focus())
}

function useDemo() {
  if (!demo.value.enabled) return
  email.value = demo.value.email
  password.value = demo.value.password
  clearErrors()
  nextTick(() => emailInput.value?.focus())
}

onMounted(async () => {
  if (route.query.timeout_minutes) {
    clearSession()
    authStore.token = null
    authStore.user = null
  }
  emailInput.value?.focus()
  try {
    const { data } = await api.get('/auth/demo')
    if (data?.enabled) {
      demo.value = data
      if (!email.value) email.value = data.email
      if (!password.value) password.value = data.password
    }
  } catch {
    demo.value = { enabled: false, email: '', password: '' }
  }
})
</script>

<style scoped>
.login-backdrop {
  background-image: radial-gradient(circle at 1px 1px, rgba(15, 43, 91, 0.14) 1px, transparent 0);
  background-size: 22px 22px;
  background-position: -11px -11px;
}

:global(.dark) .login-backdrop {
  background-image: radial-gradient(circle at 1px 1px, rgba(255, 255, 255, 0.08) 1px, transparent 0);
}
</style>
