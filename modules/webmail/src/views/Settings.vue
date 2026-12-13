<template>
  <div class="px-4 sm:px-6 py-4 pb-24 max-w-[860px] mx-auto">
    <div class="lg:hidden mb-4">
      <h1 class="text-[18px] leading-6 font-semibold text-on-surface">Settings</h1>
      <p class="text-body-sm text-muted mt-0.5">Manage your account and mail client.</p>
    </div>

    <div class="bg-surface-container-lowest border border-divider rounded-lg flex items-center gap-3 px-4 py-3">
      <div class="w-10 h-10 rounded-full bg-primary-tint flex items-center justify-center text-primary text-label-lg font-semibold shrink-0">
        {{ avatarLetter }}
      </div>
      <div class="min-w-0 flex-1">
        <span class="text-label-lg text-on-surface block">{{ displayName }}</span>
        <span class="text-body-sm text-muted">{{ authStore.email }}</span>
      </div>
    </div>

    <div class="bg-surface-container-lowest border border-divider rounded-lg px-4 py-3 mt-3">
      <div class="flex items-center gap-2">
        <MIcon name="dns" :size="16" class="text-muted" />
        <span class="text-label-md text-on-surface">Server</span>
      </div>
      <p class="text-body-sm text-muted mt-0.5 mb-2 truncate">{{ apiBaseDisplay }}</p>
      <div class="flex gap-2">
        <input v-model="apiBaseInput" type="url" placeholder="https://mail.example.com"
          class="flex-1 min-w-0 h-9 rounded-lg border border-outline-variant bg-surface-container-lowest px-2.5 text-body-md text-on-surface placeholder:text-muted/60 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"/>
        <button class="h-9 px-3 rounded-lg bg-primary text-white text-label-md hover:bg-primary-hover transition-colors" type="button" @click="saveApiBase">Save</button>
      </div>
      <p v-if="apiBaseSaved" class="text-[11px] leading-4 text-success-text mt-1.5">Saved — reloading…</p>
    </div>

    <div class="mt-3 rounded-lg border border-divider bg-surface-container-lowest overflow-hidden divide-y divide-divider">
      <!-- Email accounts -->
      <button class="w-full min-h-14 flex items-center gap-3 px-3.5 hover:bg-surface-1 transition-colors text-left" type="button" @click="router.push('/accounts')">
        <div class="w-8 h-8 rounded-md bg-surface-container flex items-center justify-center shrink-0">
          <MIcon name="manage_accounts" :size="17" class="text-muted" />
        </div>
        <div class="flex-1 text-left min-w-0">
          <span class="text-label-md text-on-surface block">Email accounts</span>
          <span class="text-[11px] leading-4 text-muted">{{ accountsStore.accounts.length }} connected</span>
        </div>
        <MIcon name="chevron_right" :size="16" class="text-muted" />
      </button>

      <!-- Expandable working sections -->
      <div v-for="s in sections" :key="s.key">
        <button class="w-full min-h-14 flex items-center gap-3 px-3.5 hover:bg-surface-1 transition-colors text-left" type="button" @click="toggle(s.key)">
          <div class="w-8 h-8 rounded-md bg-surface-container flex items-center justify-center shrink-0">
            <MIcon :name="s.icon" :size="17" class="text-muted" />
          </div>
          <div class="flex-1 text-left min-w-0">
            <span class="text-label-md text-on-surface block">{{ s.label }}</span>
            <span class="text-[11px] leading-4 text-muted">{{ s.desc }}</span>
          </div>
          <MIcon name="chevron_right" :size="16" class="text-muted transition-transform" :class="{ 'rotate-90': open === s.key }" />
        </button>

      <!-- Signature -->
      <div v-if="open === 'signature'" class="px-3.5 py-3 border-t border-divider bg-surface-1 fade-in">
        <label class="text-label-md text-on-surface font-medium">Account</label>
        <select v-model="sigAccount" class="mt-1 mb-2 w-full bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 py-2 text-body-md text-on-surface focus:outline-none">
          <option v-for="a in accountsStore.accounts" :key="a.id" :value="String(a.id)">{{ a.label || a.email }}</option>
        </select>
        <textarea v-model="sigText" rows="3" placeholder="—&#10;Sent from ScopeMail"
          class="w-full bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 py-2 text-body-md text-on-surface placeholder:text-muted/60 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20 focus:ring-2 focus:ring-primary/30"></textarea>
        <button class="mt-2 h-9 px-3 rounded-lg bg-primary text-white font-label-md text-label-md" type="button" @click="saveSignature">Save signature</button>
        <span v-if="sigSaved" class="ml-2 text-body-sm text-success-text">Saved ✓</span>
      </div>

      <!-- Templates -->
      <div v-if="open === 'templates'" class="px-3.5 py-3 border-t border-divider bg-surface-1 fade-in">
        <div v-if="!prefs.templates.length" class="text-body-sm text-muted mb-2">No templates yet. Save repeat mails (rent receipts, replies) and insert them in one tap while composing.</div>
        <div v-for="t in prefs.templates" :key="t.id" class="flex items-center justify-between gap-2 bg-surface-container rounded-lg px-3 py-2 mb-1">
          <div class="min-w-0">
            <span class="text-body-md text-on-surface font-semibold block truncate">{{ t.name }}</span>
            <span v-if="t.subject" class="text-body-sm text-muted block truncate">{{ t.subject }}</span>
          </div>
          <button class="text-error text-body-sm font-semibold shrink-0" type="button" @click="deleteTemplate(t.id)">Delete</button>
        </div>
        <div class="mt-2 space-y-2">
          <input v-model="tplName" type="text" placeholder="Template name (e.g. Rent receipt)"
            class="w-full bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 py-2 text-body-md text-on-surface placeholder:text-muted/60 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"/>
          <input v-model="tplSubject" type="text" placeholder="Subject (optional)"
            class="w-full bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 py-2 text-body-md text-on-surface placeholder:text-muted/60 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"/>
          <textarea v-model="tplBody" rows="3" placeholder="Message body…"
            class="w-full bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 py-2 text-body-md text-on-surface placeholder:text-muted/60 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"></textarea>
          <button :disabled="!tplBody.trim()" class="h-9 px-3 rounded-lg bg-primary text-white font-label-md text-label-md disabled:opacity-50" type="button" @click="saveTemplate">Save template</button>
          <span v-if="tplSaved" class="ml-2 text-body-sm text-success-text">Saved ✓</span>
        </div>
      </div>

      <!-- Auto-reply -->
      <div v-if="open === 'autoreply'" class="px-3.5 py-3 border-t border-divider bg-surface-1 fade-in">
        <label class="text-label-md text-on-surface font-medium">ScopeMail mailbox</label>
        <select v-model="vacAccount" class="mt-1 mb-2 w-full bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 py-2 text-body-md text-on-surface focus:outline-none">
          <option v-for="a in scopemailAccounts" :key="a.id" :value="String(a.id)">{{ a.label || a.email }}</option>
        </select>
        <p v-if="!scopemailAccounts.length" class="text-body-sm text-muted mb-2">Connect a ScopeMail mailbox first — auto-reply runs on the server.</p>
        <label class="flex items-center gap-2 mb-2 cursor-pointer">
          <input v-model="vacEnabled" type="checkbox" class="w-4 h-4 accent-primary" />
          <span class="text-body-sm text-on-surface">Out of office replies on</span>
        </label>
        <input v-model="vacSubject" type="text" placeholder="Subject (e.g. On leave)"
          class="mb-2 w-full bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 py-2 text-body-md text-on-surface placeholder:text-muted/60 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"/>
        <textarea v-model="vacBody" rows="3" placeholder="Message senders receive…"
          class="w-full bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 py-2 text-body-md text-on-surface placeholder:text-muted/60 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"></textarea>
        <button :disabled="vacSaving || !vacAccount" class="mt-2 h-9 px-3 rounded-lg bg-primary text-white font-label-md text-label-md disabled:opacity-50" type="button" @click="saveVacation">
          {{ vacSaving ? 'Applying…' : 'Apply auto-reply' }}
        </button>
        <p v-if="vacMsg" class="text-body-sm mt-1" :class="vacOk ? 'text-success-text' : 'text-error'">{{ vacMsg }}</p>
      </div>

      <!-- Forwarding -->
      <div v-if="open === 'forwarding'" class="px-3.5 py-3 border-t border-divider bg-surface-1 fade-in">
        <label class="text-label-md text-on-surface font-medium">ScopeMail mailbox</label>
        <select v-model="fwdAccount" class="mt-1 mb-2 w-full bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 py-2 text-body-md text-on-surface focus:outline-none">
          <option v-for="a in scopemailAccounts" :key="a.id" :value="String(a.id)">{{ a.label || a.email }}</option>
        </select>
        <p v-if="!scopemailAccounts.length" class="text-body-sm text-muted mb-2">Connect a ScopeMail mailbox first — forwarding runs on the server.</p>
        <label class="flex items-center gap-2 mb-2 cursor-pointer">
          <input v-model="fwdEnabled" type="checkbox" class="w-4 h-4 accent-primary" />
          <span class="text-body-sm text-on-surface">Forward incoming mail</span>
        </label>
        <input v-model="fwdTo" type="email" placeholder="forward-to@example.com"
          class="mb-2 w-full bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 py-2 text-body-md text-on-surface placeholder:text-muted/60 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"/>
        <button :disabled="fwdSaving || !fwdAccount" class="mt-1 h-9 px-3 rounded-lg bg-primary text-white font-label-md text-label-md disabled:opacity-50" type="button" @click="saveForwarding">
          {{ fwdSaving ? 'Applying…' : 'Apply forwarding' }}
        </button>
        <p v-if="fwdMsg" class="text-body-sm mt-1" :class="fwdOk ? 'text-success-text' : 'text-error'">{{ fwdMsg }}</p>
      </div>

      <!-- Password -->
      <div v-if="open === 'password'" class="px-3.5 py-3 border-t border-divider bg-surface-1 fade-in">
        <input v-model="pwCurrent" type="password" placeholder="Current password" autocomplete="current-password"
          class="mb-2 w-full bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 py-2 text-body-md text-on-surface placeholder:text-muted/60 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"/>
        <input v-model="pwNext" type="password" placeholder="New password (min 8 chars)" autocomplete="new-password"
          class="mb-2 w-full bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 py-2 text-body-md text-on-surface placeholder:text-muted/60 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"/>
        <button :disabled="pwSaving" class="h-9 px-3 rounded-lg bg-primary text-white font-label-md text-label-md disabled:opacity-50" type="button" @click="changePassword">
          {{ pwSaving ? 'Changing…' : 'Change password' }}
        </button>
        <p v-if="pwMsg" class="text-body-sm mt-1" :class="pwOk ? 'text-success-text' : 'text-error'">{{ pwMsg }}</p>
      </div>

      <!-- Sessions -->
      <div v-if="open === 'sessions'" class="px-3.5 py-3 border-t border-divider bg-surface-1 fade-in">
        <div v-for="s in sessions" :key="s.key || s.session_key" class="flex items-center justify-between bg-surface-container rounded-lg px-3 py-2 mb-1">
          <span class="text-body-sm text-on-surface truncate">{{ s.device || s.user_agent || 'Session' }}</span>
          <button class="text-error text-body-sm font-semibold shrink-0" type="button" @click="revokeSession(s.key || s.session_key)">Revoke</button>
        </div>
        <p v-if="!sessions.length" class="text-body-sm text-muted">No other sessions found.</p>
      </div>

      <!-- Blocked senders -->
      <div v-if="open === 'blocked'" class="px-3.5 py-3 border-t border-divider bg-surface-1 fade-in">
        <div v-if="!prefs.blocked.length" class="text-body-sm text-muted mb-2">Nobody blocked. Mail from blocked senders is hidden from the inbox.</div>
        <div v-for="b in prefs.blocked" :key="b" class="flex items-center justify-between bg-surface-container rounded-lg px-3 py-2 mb-1">
          <span class="text-body-sm text-on-surface truncate">{{ b }}</span>
          <button class="text-error text-body-sm font-semibold" type="button" @click="unblockSender(b)">Unblock</button>
        </div>
        <div class="flex gap-2 mt-2">
          <input v-model="blockInput" type="email" placeholder="spammer@example.com"
            class="flex-1 min-w-0 bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 py-2 text-body-md text-on-surface placeholder:text-muted/60 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"/>
          <button class="px-4 rounded-lg bg-primary text-white font-label-md" type="button" @click="addBlock">Block</button>
        </div>
      </div>

      <!-- Display -->
      <div v-if="open === 'display'" class="px-3.5 py-3 border-t border-divider bg-surface-1 fade-in space-y-3">
        <div>
          <p class="text-label-md text-on-surface font-medium mb-1">Appearance</p>
          <div class="flex gap-2">
            <button v-for="o in [['light','Light'],['dark','Dark']]" :key="o[0]"
              class="flex-1 h-8 rounded-md border text-[11px] leading-4 font-semibold transition-colors"
              :class="prefs.theme === o[0] ? 'bg-primary-tint text-primary border-primary/30' : 'bg-surface-container-lowest text-on-surface-variant border-outline-variant'"
              type="button" @click="prefs.theme = o[0]">{{ o[1] }}</button>
          </div>
        </div>
        <div>
          <p class="text-label-md text-on-surface font-medium mb-1">Text size</p>
          <div class="flex gap-2">
            <button v-for="o in [['s','Small'],['m','Medium'],['l','Large']]" :key="o[0]"
              class="flex-1 h-8 rounded-md border text-[11px] leading-4 font-semibold transition-colors"
              :class="prefs.fontSize === o[0] ? 'bg-primary-tint text-primary border-primary/30' : 'bg-surface-container-lowest text-on-surface-variant border-outline-variant'"
              type="button" @click="prefs.fontSize = o[0]">{{ o[1] }}</button>
          </div>
        </div>
        <div>
          <p class="text-label-md text-on-surface font-medium mb-1">Density</p>
          <div class="flex gap-2">
            <button v-for="o in [['comfortable','Comfortable'],['compact','Compact']]" :key="o[0]"
              class="flex-1 h-8 rounded-md border text-[11px] leading-4 font-semibold transition-colors"
              :class="prefs.density === o[0] ? 'bg-primary-tint text-primary border-primary/30' : 'bg-surface-container-lowest text-on-surface-variant border-outline-variant'"
              type="button" @click="prefs.density = o[0]">{{ o[1] }}</button>
          </div>
        </div>
      </div>

      <!-- Sync -->
      <div v-if="open === 'sync'" class="px-3.5 py-3 border-t border-divider bg-surface-1 fade-in space-y-3">
        <div>
          <p class="text-label-md text-on-surface font-medium mb-1">Messages per sync</p>
          <div class="flex gap-2">
            <button v-for="n in [25, 50, 100]" :key="n"
              class="flex-1 h-8 rounded-md border text-[11px] leading-4 font-semibold transition-colors"
              :class="prefs.syncLimit === n ? 'bg-primary-tint text-primary border-primary/30' : 'bg-surface-container-lowest text-on-surface-variant border-outline-variant'"
              type="button" @click="prefs.syncLimit = n">{{ n }}</button>
          </div>
        </div>
        <div>
          <p class="text-label-md text-on-surface font-medium mb-1">Auto-refresh inbox</p>
          <div class="flex gap-2">
            <button v-for="o in [[0,'Off'],[60,'1 min'],[300,'5 min']]" :key="o[0]"
              class="flex-1 h-8 rounded-md border text-[11px] leading-4 font-semibold transition-colors"
              :class="prefs.autoSyncSec === o[0] ? 'bg-primary-tint text-primary border-primary/30' : 'bg-surface-container-lowest text-on-surface-variant border-outline-variant'"
              type="button" @click="prefs.autoSyncSec = o[0]">{{ o[1] }}</button>
          </div>
        </div>
      </div>

      <!-- Notifications -->
      <div v-if="open === 'notifications'" class="px-3.5 py-3 border-t border-divider bg-surface-1 fade-in">
        <label class="flex items-center gap-2 cursor-pointer">
          <input v-model="prefs.notifyNew" type="checkbox" class="w-4 h-4 accent-primary" />
          <span class="text-body-sm text-on-surface">Alert me about new mail</span>
        </label>
        <p class="text-body-sm text-muted mt-1">Shows an alert when new mail arrives while the app syncs. True push notifications need a Firebase key (see docs).</p>
      </div>

      <!-- Security -->
      <div v-if="open === 'security'" class="px-3.5 py-3 border-t border-divider bg-surface-1 fade-in text-body-sm text-muted space-y-3">
        <div class="flex items-start gap-2.5">
          <MIcon name="lock" :size="16" class="text-muted mt-0.5 shrink-0" />
          <p>Mail connections use TLS 1.3. Account passwords are encrypted on the server and never shown again.</p>
        </div>
        <div class="flex items-start gap-2.5">
          <MIcon name="admin_panel_settings" :size="16" class="text-muted mt-0.5 shrink-0" />
          <p>Two-factor authentication is managed in the admin console under Account → Security.</p>
        </div>
        <label class="flex items-start gap-2.5 cursor-pointer pt-1">
          <input v-model="prefs.blockRemote" type="checkbox" class="w-4 h-4 accent-primary mt-0.5" />
          <span><span class="text-on-surface font-medium">Block remote images and trackers</span><br/>Senders can't tell when you open mail. Use "Load images" on any message to allow them once.</span>
        </label>
      </div>
      </div>
    </div>

    <div class="pt-4">
      <button
        class="w-full h-9 flex items-center justify-center gap-2 rounded-lg border border-error/20 text-error text-label-md hover:bg-error-container transition-colors"
        type="button"
        @click="logout"
      >
        <MIcon name="logout" :size="16" />
        <span>Sign out</span>
      </button>
    </div>
    <p class="text-center text-[10px] leading-4 text-muted pt-2">ScopeMail Client v0.1.0</p>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import MIcon from '@/components/MIcon.vue'
import { useAuthStore } from '@/store/auth'
import { useAccountsStore } from '@/store/accounts'
import { usePrefs } from '@/store/prefs'
import { resolveApiBase, setApiBase } from '@/api/client'
import { gatewayApi } from '@/api/gatewayApi'

const router = useRouter()
const authStore = useAuthStore()
const accountsStore = useAccountsStore()
const { prefs, setSignature, signatureFor, blockSender, unblockSender, addTemplate, deleteTemplate } = usePrefs()

const avatarLetter = computed(() =>
  (displayName.value?.[0] || authStore.email?.[0] || 'I').toUpperCase()
)
const displayName = computed(() => ((authStore.user?.first_name || '') + ' ' + (authStore.user?.last_name || '')).trim() || 'ScopeMail User')

const apiBaseInput = ref(localStorage.getItem('api_base') || '')
const apiBaseSaved = ref(false)
const apiBaseDisplay = computed(() => {
  const b = resolveApiBase()
  return b.startsWith('/') ? `${window.location.origin}${b}` : b
})

function saveApiBase() {
  setApiBase(apiBaseInput.value)
  apiBaseSaved.value = true
  setTimeout(() => window.location.reload(), 600)
}

const open = ref('')
function toggle(key) {
  open.value = open.value === key ? '' : key
  if (open.value === 'autoreply') loadVacation()
  if (open.value === 'forwarding') loadForwarding()
  if (open.value === 'sessions') loadSessions()
  if (open.value === 'signature' && !sigAccount.value && accountsStore.accounts.length) {
    sigAccount.value = String(accountsStore.accounts[0].id)
    sigText.value = signatureFor(sigAccount.value)
  }
}

const sections = [
  { key: 'signature', label: 'Signature', icon: 'draw', desc: 'Appended to mails you send' },
  { key: 'templates', label: 'Templates', icon: 'description', desc: `${prefs.value.templates.length} saved` },
  { key: 'password', label: 'Password', icon: 'lock', desc: 'Change account password' },
  { key: 'sessions', label: 'Sessions', icon: 'person', desc: 'Devices signed in' },
  { key: 'blocked', label: 'Blocked Senders', icon: 'block', desc: `${prefs.value.blocked.length} blocked` },
  { key: 'display', label: 'Display', icon: 'palette', desc: 'Appearance, text size, density' },
  { key: 'sync', label: 'Sync Settings', icon: 'sync', desc: 'Batch size, auto-refresh' },
  { key: 'notifications', label: 'Notifications', icon: 'notifications', desc: prefs.value.notifyNew ? 'New-mail alerts on' : 'New-mail alerts off' },
  { key: 'security', label: 'Security', icon: 'shield', desc: 'TLS, encryption, 2FA' },
]

// Signature
const sigAccount = ref('')
const sigText = ref('')
const sigSaved = ref(false)
watch(sigAccount, (id) => { sigText.value = signatureFor(id); sigSaved.value = false })
function saveSignature() {
  if (!sigAccount.value) return
  setSignature(sigAccount.value, sigText.value)
  sigSaved.value = true
  setTimeout(() => { sigSaved.value = false }, 2000)
}

// Templates
const tplName = ref('')
const tplSubject = ref('')
const tplBody = ref('')
const tplSaved = ref(false)
function saveTemplate() {
  if (!tplBody.value.trim()) return
  addTemplate(tplName.value, tplSubject.value, tplBody.value)
  tplName.value = ''
  tplSubject.value = ''
  tplBody.value = ''
  tplSaved.value = true
  setTimeout(() => { tplSaved.value = false }, 2000)
}

// Auto-reply
const scopemailAccounts = computed(() => accountsStore.accounts.filter(a => a.provider === 'scopemail'))
const vacAccount = ref('')
const vacEnabled = ref(false)
const vacSubject = ref('')
const vacBody = ref('')
const vacSaving = ref(false)
const vacMsg = ref('')
const vacOk = ref(false)

async function loadVacation() {
  vacMsg.value = ''
  if (!vacAccount.value && scopemailAccounts.value.length) {
    vacAccount.value = String(scopemailAccounts.value[0].id)
  }
  if (!vacAccount.value) return
  try {
    const res = await gatewayApi.getVacation(vacAccount.value)
    vacEnabled.value = !!res.data?.enabled
    vacSubject.value = res.data?.subject || ''
    vacBody.value = res.data?.body || ''
  } catch {
    vacEnabled.value = false
  }
}
watch(vacAccount, loadVacation)

async function saveVacation() {
  if (!vacAccount.value) return
  vacSaving.value = true
  vacMsg.value = ''
  try {
    await gatewayApi.setVacation(vacAccount.value, {
      enabled: vacEnabled.value,
      subject: vacSubject.value,
      body: vacBody.value,
    })
    vacOk.value = true
    vacMsg.value = vacEnabled.value ? 'Auto-reply is live on the server ✓' : 'Auto-reply turned off ✓'
  } catch (e) {
    vacOk.value = false
    vacMsg.value = e.response?.data?.detail || e.response?.data?.error || 'Could not save auto-reply'
  } finally {
    vacSaving.value = false
  }
}

// Forwarding
const fwdAccount = ref('')
const fwdEnabled = ref(false)
const fwdTo = ref('')
const fwdSaving = ref(false)
const fwdMsg = ref('')
const fwdOk = ref(false)

async function loadForwarding() {
  fwdMsg.value = ''
  if (!fwdAccount.value && scopemailAccounts.value.length) {
    fwdAccount.value = String(scopemailAccounts.value[0].id)
  }
  if (!fwdAccount.value) return
  try {
    const res = await gatewayApi.getForwarding(fwdAccount.value)
    fwdEnabled.value = !!res.data?.enabled
    fwdTo.value = res.data?.forward_to || ''
  } catch {
    fwdEnabled.value = false
  }
}
watch(fwdAccount, loadForwarding)

async function saveForwarding() {
  if (!fwdAccount.value) return
  fwdSaving.value = true
  fwdMsg.value = ''
  try {
    await gatewayApi.setForwarding(fwdAccount.value, {
      enabled: fwdEnabled.value, forward_to: fwdTo.value,
    })
    fwdOk.value = true
    fwdMsg.value = fwdEnabled.value ? 'Forwarding is live ✓' : 'Forwarding turned off ✓'
  } catch (e) {
    fwdOk.value = false
    fwdMsg.value = e.response?.data?.detail || e.response?.data?.error || 'Could not save forwarding'
  } finally {
    fwdSaving.value = false
  }
}

// Password
const pwCurrent = ref('')
const pwNext = ref('')
const pwSaving = ref(false)
const pwMsg = ref('')
const pwOk = ref(false)

async function changePassword() {
  pwMsg.value = ''
  if ((pwNext.value || '').length < 8) {
    pwOk.value = false
    pwMsg.value = 'New password must be at least 8 characters.'
    return
  }
  pwSaving.value = true
  try {
    await gatewayApi.changePassword(pwCurrent.value, pwNext.value)
    pwCurrent.value = ''
    pwNext.value = ''
    pwOk.value = true
    pwMsg.value = 'Password changed ✓'
  } catch (e) {
    pwOk.value = false
    pwMsg.value = e.response?.data?.error || e.response?.data?.detail || 'Password change failed'
  } finally {
    pwSaving.value = false
  }
}

// Sessions
const sessions = ref([])

async function loadSessions() {
  try {
    const res = await gatewayApi.sessions()
    sessions.value = res.data || []
  } catch {
    sessions.value = []
  }
}

async function revokeSession(key) {
  try {
    await gatewayApi.revokeSession(key)
    sessions.value = sessions.value.filter((s) => (s.key || s.session_key) !== key)
  } catch { /* keep list */ }
}

// Blocked
const blockInput = ref('')
function addBlock() {
  if (!blockInput.value.trim()) return
  blockSender(blockInput.value)
  blockInput.value = ''
}

function logout() {
  authStore.logout()
  router.push('/login')
}

watch(() => prefs.value.notifyNew, async (on) => {
  if (!on) return
  try {
    const { LocalNotifications } = await import('@capacitor/local-notifications')
    await LocalNotifications.requestPermissions()
  } catch { /* web fallback handled in Inbox */ }
  try {
    if ('Notification' in window && Notification.permission === 'default') {
      await Notification.requestPermission()
    }
  } catch { /* ignore */ }
})

onMounted(() => {
  accountsStore.loadAccounts()
})
</script>
