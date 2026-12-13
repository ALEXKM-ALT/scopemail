<template>
  <div class="flex flex-col min-h-screen min-h-[100dvh] pb-safe bg-surface-1">
    <header class="sticky top-0 inset-x-0 z-50 bg-surface-container-lowest/95 backdrop-blur border-b border-divider pt-safe">
      <div class="h-14 px-3 flex items-center gap-1">
        <button class="w-9 h-9 flex items-center justify-center rounded-md text-muted hover:text-on-surface hover:bg-surface-container transition-colors" type="button" aria-label="Back" @click="back">
          <MIcon name="arrow_back" :size="20" />
        </button>
        <h1 class="text-headline-sm text-on-surface truncate">Add account</h1>
      </div>
    </header>

    <main class="flex-1 px-4 sm:px-6 py-4 pb-24 max-w-[860px] mx-auto w-full">
      <!-- Step 1: provider -->
      <div v-if="step === 1">
        <p class="text-body-md text-on-surface mb-3">Choose your email provider</p>
        <div class="rounded-lg border border-divider bg-surface-container-lowest overflow-hidden divide-y divide-divider">
          <button
            v-for="p in orderedProviders"
            :key="p.id"
            class="w-full flex items-center gap-3 px-3.5 py-3 hover:bg-surface-1 transition-colors text-left"
            type="button"
            @click="pickProvider(p)"
          >
            <span class="w-9 h-9 rounded-md flex items-center justify-center shrink-0" :style="{ background: brandBg(p.id), color: '#fff' }">
              <MIcon :name="brandIcon(p.id)" :size="20" />
            </span>
            <span class="flex-1 min-w-0">
              <span class="text-label-md text-on-surface block">{{ brandName(p) }}</span>
              <span class="text-[11px] leading-4 text-muted block">{{ brandSub(p.id) }}</span>
            </span>
            <span v-if="p.id === 'scopemail'" class="text-[11px] leading-4 font-medium text-primary bg-primary-tint rounded-pill px-1.5">Recommended</span>
            <MIcon name="chevron_right" :size="16" class="text-muted shrink-0" />
          </button>
        </div>
      </div>

      <!-- Step 1b: OAuth -->
      <div v-else-if="step === 'oauth'">
        <div class="bg-surface-container-lowest border border-divider rounded-lg p-6 text-center">
          <div class="w-10 h-10 mx-auto rounded-full bg-primary-tint flex items-center justify-center font-semibold text-primary text-label-lg mb-3">
            {{ selected?.label?.[0] }}
          </div>
          <p class="text-headline-sm text-on-surface mb-1">Connect {{ selected?.label }}</p>
          <p class="text-body-sm text-muted mb-4 max-w-sm mx-auto">
            {{ selected?.label }} uses secure sign-in. You'll approve access in your browser, then return here.
          </p>
          <button
            :disabled="oauthLoading"
            class="w-full h-9 rounded-lg bg-primary text-white text-label-md hover:bg-primary-hover transition-colors disabled:opacity-50 flex items-center justify-center gap-2"
            type="button"
            @click="startOAuth"
          >
            <MIcon v-if="oauthLoading" name="sync" :size="16" class="animate-spin"/>
            <MIcon v-else name="login" :size="16" />
            <span>{{ oauthLoading ? 'Opening…' : `Sign in with ${selected?.label}` }}</span>
          </button>
          <button class="mt-2 w-full h-8 rounded-md text-primary text-label-md hover:bg-surface-1" type="button" @click="useAppPassword">Use an app password instead</button>
          <button class="mt-1 w-full h-8 rounded-md text-muted text-label-md hover:bg-surface-1" type="button" @click="step = 1">Back</button>
        </div>
      </div>

      <!-- Step 2: credentials -->
      <div v-else-if="step === 2">
        <div class="bg-surface-container-lowest border border-divider rounded-lg p-4 space-y-3">
          <div class="flex items-center gap-2.5 pb-3 border-b border-divider">
            <div class="w-8 h-8 rounded-md bg-primary-tint flex items-center justify-center font-semibold text-primary text-label-md">{{ selected?.label?.[0] }}</div>
            <div>
              <p class="text-label-md text-on-surface">{{ selected?.label }}</p>
              <p class="text-[11px] leading-4 text-muted">{{ selected?.hint }}</p>
            </div>
          </div>

          <div>
            <label class="text-label-md text-on-surface block">Email address</label>
            <input v-model="form.email" type="email" required placeholder="you@example.com"
              class="mt-1 w-full h-9 bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 text-body-md text-on-surface placeholder:text-muted/60 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"/>
          </div>
          <div>
            <label class="text-label-md text-on-surface block">Password{{ ['icloud', 'yahoo', 'gmail', 'outlook'].includes(selected?.id) ? ' (app-specific)' : '' }}</label>
            <div class="relative mt-1">
              <input v-model="form.password" :type="showPw ? 'text' : 'password'" required placeholder="••••••••" autocomplete="new-password"
                class="w-full h-9 bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 pr-10 text-body-md text-on-surface placeholder:text-muted/60 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"/>
              <button :aria-label="showPw ? 'Hide password' : 'Show password'" :title="showPw ? 'Hide password' : 'Show password'"
                class="absolute right-1 top-1/2 -translate-y-1/2 w-7 h-7 rounded-md flex items-center justify-center text-muted hover:text-on-surface hover:bg-surface-container transition-colors"
                type="button" @click="showPw = !showPw">
                <MIcon :name="showPw ? 'visibility_off' : 'visibility'" :size="16" />
              </button>
            </div>
          </div>
          <div v-if="selected?.id === 'gmail'" class="px-2.5 py-2 rounded-md bg-surface-container text-body-sm text-muted">
            Gmail needs an <strong class="text-on-surface">App Password</strong>: Google Account → Security → 2-Step Verification → App passwords → create one for “Mail”, then paste it here. Your normal password won't work.
          </div>
          <div v-if="selected?.id === 'outlook'" class="px-2.5 py-2 rounded-md bg-surface-container text-body-sm text-muted">
            For Outlook/Hotmail with 2-step verification on, create an <strong class="text-on-surface">app password</strong> (Microsoft Account → Security → Advanced security options) and paste it here.
          </div>
          <div>
            <label class="text-label-md text-on-surface block">Label <span class="text-muted font-normal">(optional)</span></label>
            <input v-model="form.label" type="text" placeholder="e.g. Work, Personal"
              class="mt-1 w-full h-9 bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 text-body-md text-on-surface placeholder:text-muted/60 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"/>
          </div>

          <button class="w-full text-left text-primary text-label-md py-1 hover:underline underline-offset-2" type="button" @click="showAdvanced = !showAdvanced">
            {{ showAdvanced ? 'Hide advanced server settings' : 'Show advanced server settings' }}
          </button>
          <div v-if="showAdvanced" class="grid grid-cols-2 gap-2">
            <div>
              <label class="text-label-md text-on-surface block">IMAP host</label>
              <input v-model="form.imap_host" type="text" class="mt-1 w-full h-9 bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 text-body-md text-on-surface focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"/>
            </div>
            <div>
              <label class="text-label-md text-on-surface block">IMAP port</label>
              <input v-model.number="form.imap_port" type="number" class="mt-1 w-full h-9 bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 text-body-md text-on-surface focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"/>
            </div>
            <div>
              <label class="text-label-md text-on-surface block">SMTP host</label>
              <input v-model="form.smtp_host" type="text" class="mt-1 w-full h-9 bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 text-body-md text-on-surface focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"/>
            </div>
            <div>
              <label class="text-label-md text-on-surface block">SMTP port</label>
              <input v-model.number="form.smtp_port" type="number" class="mt-1 w-full h-9 bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 text-body-md text-on-surface focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"/>
            </div>
          </div>

          <div v-if="error" class="flex items-start gap-2 px-2.5 py-2 rounded-md bg-error-container text-on-error-container fade-in">
            <MIcon name="error" :size="15" class="shrink-0 mt-0.5"/>
            <span class="text-body-sm">{{ error }}</span>
          </div>

          <button
            :disabled="saving || !form.email || !form.password"
            class="w-full h-9 rounded-lg bg-primary text-white text-label-md hover:bg-primary-hover transition-colors disabled:opacity-50 flex items-center justify-center gap-2"
            type="button"
            @click="save"
          >
            <MIcon v-if="saving" name="sync" :size="16" class="animate-spin"/>
            <span>{{ saving ? 'Verifying connection…' : 'Verify and add account' }}</span>
          </button>
          <button class="w-full h-8 rounded-md text-muted text-label-md hover:bg-surface-1" type="button" @click="step = 1">Back</button>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import MIcon from '@/components/MIcon.vue'
import { useAccountsStore } from '@/store/accounts'
import { gatewayApi } from '@/api/gatewayApi'

const router = useRouter()
const accountsStore = useAccountsStore()

const step = ref(1)
const provider = ref('')
const showAdvanced = ref(false)
const showPw = ref(false)
const saving = ref(false)
const oauthLoading = ref(false)
const error = ref('')

const form = ref({
  email: '', password: '', label: '',
  imap_host: '', imap_port: 993, smtp_host: '', smtp_port: 587
})

const selected = computed(() => accountsStore.providers.find(p => p.id === provider.value))

function friendlyError(raw) {
  const msg = String(raw || 'Could not add account')
  if (/application-specific password/i.test(msg)) {
    if (provider.value === 'gmail') {
      return 'Google rejected this password. Gmail needs an App Password, not your normal password: ' +
        'Google Account → Security → turn on 2-Step Verification → App passwords → create one for “Mail” → paste it here.'
    }
    return 'This provider needs an app-specific password (create one in your account security settings), not your normal password.'
  }
  if (/auth(entication)? failed|invalid credentials|login failed/i.test(msg)) {
    return 'Sign-in failed — check the email address and password, then try again.'
  }
  if (/timed out|timeout|network|econnrefused|enotfound/i.test(msg)) {
    return 'Could not reach the mail server. Check the server, port and connection, or try again.'
  }
  return msg
}

const BRANDS = {
    scopemail: { name: 'ScopeMail', sub: 'ScopeMail mailbox', icon: 'mail', bg: '#0B57D0' },
  gmail: { name: 'Gmail', sub: 'Google account', icon: 'brand_g', bg: '#DB4437' },
  outlook: { name: 'Outlook', sub: 'Microsoft account', icon: 'brand_o', bg: '#0F6CBD' },
  icloud: { name: 'iCloud', sub: 'Apple iCloud Mail', icon: 'cloud', bg: '#111111' },
  yahoo: { name: 'Yahoo', sub: 'Yahoo Mail', icon: 'brand_y', bg: '#6001D2' },
  other: { name: 'Other', sub: 'IMAP / SMTP', icon: 'settings', bg: '#5F6368' },
}
const ORDER = ['scopemail', 'gmail', 'outlook', 'icloud', 'yahoo', 'other']

const orderedProviders = computed(() => {
  const list = [...accountsStore.providers]
  list.sort((a, b) => {
    const ia = ORDER.includes(a.id) ? ORDER.indexOf(a.id) : 99
    const ib = ORDER.includes(b.id) ? ORDER.indexOf(b.id) : 99
    return ia - ib
  })
  return list
})

function brandOf(p) {
  return BRANDS[p.id] || { name: p.label, sub: p.hint || 'Email account', icon: 'mail', bg: '#5F6368' }
}
function brandName(p) { return brandOf(p).name }
function brandSub(id) { return (BRANDS[id] || {}).sub || '' }
function brandIcon(id) { return (BRANDS[id] || {}).icon || 'mail' }
function brandBg(id) { return (BRANDS[id] || {}).bg || '#5F6368' }

function pickProvider(p) {
  provider.value = p.id
  form.value.imap_host = p.imap_host
  form.value.imap_port = p.imap_port
  form.value.smtp_host = p.smtp_host
  form.value.smtp_port = p.smtp_port
  // Tapping a provider moves forward immediately; unconfigured OAuth
  // quietly falls through to app-password credentials (no debug labels).
  if (p.auth === 'oauth' && p.oauth_configured) step.value = 'oauth'
  else step.value = 2
}

function useAppPassword() {
  // Fall through to manual credentials with the provider preset prefilled
  // (e.g. Gmail + an App Password from Google Account settings).
  error.value = ''
  oauthLoading.value = false
  step.value = 2
}

function back() {
  if (step.value === 2 || step.value === 'oauth') step.value = 1
  else router.push('/accounts')
}

async function save() {
  error.value = ''
  saving.value = true
  const res = await accountsStore.addAccount({
    provider: provider.value,
    label: form.value.label,
    email: form.value.email,
    password: form.value.password,
    imap_host: form.value.imap_host,
    imap_port: form.value.imap_port,
    imap_security: form.value.imap_port === 993 ? 'ssl' : 'starttls',
    smtp_host: form.value.smtp_host,
    smtp_port: form.value.smtp_port,
    smtp_security: form.value.smtp_port === 465 ? 'ssl' : 'starttls',
    username: form.value.email
  })
  saving.value = false
  if (res.success) {
    if (res.account?.oauth_required) {
      error.value = 'Account saved — complete sign-in to finish connecting.'
      return
    }
    router.push('/')
  } else {
    error.value = friendlyError(res.error)
  }
}

async function startOAuth() {
  oauthLoading.value = true
  try {
    sessionStorage.setItem('oauth_provider', provider.value)
    sessionStorage.setItem('oauth_email', form.value?.email || '')
    const res = await gatewayApi.oauthUrl(provider.value, 'mail-app')
    window.location.href = res.data.url
  } catch (e) {
    const data = e.response?.data || {}
    if (data.code === 'provider_not_configured' || data.code === 'oauth_unsupported') {
      error.value = ''
      oauthLoading.value = false
      step.value = 2
      return
    }
    error.value = data.detail || 'Could not start sign-in'
    oauthLoading.value = false
  }
}

onMounted(() => {
  accountsStore.loadProviders()
})
</script>
