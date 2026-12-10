<template>
  <div class="flex flex-col min-h-screen min-h-[100dvh] pb-safe bg-surface-1">
    <header class="sticky top-0 inset-x-0 z-50 bg-surface-container-lowest/95 backdrop-blur border-b border-divider pt-safe">
      <div class="h-14 px-3 flex items-center gap-1">
        <button class="w-9 h-9 flex items-center justify-center rounded-md text-muted hover:text-on-surface hover:bg-surface-container transition-colors" type="button" aria-label="Back to settings" @click="router.push('/settings')">
          <MIcon name="arrow_back" :size="20" />
        </button>
        <h1 class="text-headline-sm text-on-surface truncate">Email accounts</h1>
      </div>
    </header>

    <main class="flex-1 px-4 sm:px-6 py-4 pb-24 max-w-[860px] mx-auto w-full">
      <p class="text-body-sm text-muted mb-4">
        Your ScopeMail mailbox is managed by the server. Connect Gmail, Outlook or any IMAP
        account to read and send from it here, side by side.
      </p>

      <button
        class="mb-4 h-9 px-3 rounded-lg bg-primary text-white text-label-md hover:bg-primary-hover transition-colors flex items-center gap-2"
        type="button"
        @click="router.push('/accounts/add')"
      >
        <MIcon name="add" :size="18" />
        <span>Add account</span>
      </button>

      <div v-if="accountsStore.loading" class="flex items-center justify-center py-10 text-muted gap-2">
        <MIcon name="sync" :size="18" class="animate-spin"/>
        <span class="text-body-md">Loading accounts…</span>
      </div>

      <div v-else-if="accountsStore.accounts.length === 0" class="flex flex-col items-center justify-center py-12 text-center">
        <MIcon name="manage_accounts" :size="40" class="text-muted/40 mb-3"/>
        <span class="text-headline-sm text-on-surface">Mailbox unavailable</span>
        <span class="text-body-sm text-muted mt-1">Contact your administrator if this continues.</span>
      </div>

      <div v-else class="flex flex-col gap-2">
        <div
          v-for="a in accountsStore.accounts"
          :key="a.id"
          class="bg-surface-container-lowest border border-divider rounded-lg p-3"
        >
          <div class="flex items-center gap-3">
            <div class="w-9 h-9 rounded-full flex items-center justify-center font-semibold text-label-md shrink-0"
              :class="isActive(a) ? 'bg-primary text-white' : 'bg-surface-container text-muted'">
              {{ (a.label || a.email || '?')[0].toUpperCase() }}
            </div>
            <div class="min-w-0 flex-1 cursor-pointer" @click="select(a)">
              <span class="text-label-md text-on-surface block truncate">{{ a.label }}</span>
              <span class="text-body-sm text-muted block truncate">{{ a.email }}</span>
              <span class="text-[11px] leading-4 text-muted/80">{{ a.provider_label }}</span>
            </div>
            <span v-if="isActive(a)" class="inline-flex items-center gap-1 px-1.5 h-5 rounded-md bg-success-tint text-success-text text-[11px] font-medium">
              <MIcon name="check" :size="11" />
              <span>Active</span>
            </span>
          </div>
          <div v-if="testingId === a.id" class="flex items-center gap-2 mt-2 text-body-sm text-muted">
            <MIcon name="sync" :size="14" class="animate-spin"/>
            <span>Testing connection…</span>
          </div>
          <div v-if="testResult[a.id]" class="mt-2 px-2.5 py-2 rounded-md text-body-sm border fade-in"
            :class="testResult[a.id].success ? 'bg-success-tint text-success-text border-success/20' : 'bg-error-container text-on-error-container border-error/20'">
            {{ testResult[a.id].message }}
          </div>
          <div class="flex items-center gap-2 mt-3">
            <button v-if="!isActive(a)" class="h-8 px-3 rounded-md border border-outline-variant bg-surface-container-lowest text-on-surface text-label-md hover:bg-surface-1 transition-colors" type="button" @click="select(a)">Switch to</button>
            <button class="h-8 px-3 rounded-md border border-outline-variant bg-surface-container-lowest text-on-surface text-label-md hover:bg-surface-1 transition-colors" type="button" @click="test(a)">Test connection</button>
            <button v-if="!a.managed" class="h-8 px-3 rounded-md border border-outline-variant bg-surface-container-lowest text-on-surface text-label-md hover:bg-surface-1 transition-colors" type="button" @click="editAccount(a)">Edit</button>
            <button v-if="!a.managed" class="h-8 px-3 rounded-md text-error text-label-md hover:bg-error-container transition-colors ml-auto" type="button" @click="remove(a)">Remove</button>
            <span v-if="a.managed" class="ml-auto text-[11px] leading-4 text-muted">Managed by the server</span>
          </div>
        </div>
      </div>
    </main>

    <!-- Edit Account Modal -->
    <div v-if="editing" class="fixed inset-0 z-[100] flex items-end sm:items-center justify-center bg-inverse-surface/50" @click.self="editing = null">
      <div class="w-full sm:max-w-md bg-surface-container-lowest rounded-t-xl sm:rounded-dialog border border-outline-variant p-4 shadow-xl fade-in">
        <div class="flex items-center justify-between mb-3">
          <h2 class="text-headline-sm text-on-surface">Edit account</h2>
          <button class="w-8 h-8 rounded-md flex items-center justify-center text-muted hover:bg-surface-container" type="button" aria-label="Close" @click="editing = null">
            <MIcon name="close" :size="18" />
          </button>
        </div>
        <label class="text-label-md text-on-surface block">Label</label>
        <input v-model="editForm.label" type="text" placeholder="Work, Personal…"
          class="mt-1 mb-2.5 w-full h-9 bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 text-body-md text-on-surface placeholder:text-muted/60 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"/>
        <label class="text-label-md text-on-surface block">IMAP host</label>
        <input v-model="editForm.imap_host" type="text" placeholder="imap.example.com"
          class="mt-1 mb-2.5 w-full h-9 bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 text-body-md text-on-surface placeholder:text-muted/60 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"/>
        <label class="text-label-md text-on-surface block">IMAP port</label>
        <input v-model.number="editForm.imap_port" type="number" placeholder="993"
          class="mt-1 mb-2.5 w-full h-9 bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 text-body-md text-on-surface placeholder:text-muted/60 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"/>
        <label class="text-label-md text-on-surface block">SMTP host</label>
        <input v-model="editForm.smtp_host" type="text" placeholder="smtp.example.com"
          class="mt-1 mb-2.5 w-full h-9 bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 text-body-md text-on-surface placeholder:text-muted/60 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"/>
        <label class="text-label-md text-on-surface block">SMTP port</label>
        <input v-model.number="editForm.smtp_port" type="number" placeholder="587"
          class="mt-1 mb-2.5 w-full h-9 bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 text-body-md text-on-surface placeholder:text-muted/60 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"/>
        <label class="text-label-md text-on-surface block">Password <span class="text-muted font-normal">(leave blank to keep current)</span></label>
        <input v-model="editForm.password" type="password" placeholder="••••••••" autocomplete="new-password"
          class="mt-1 mb-3 w-full h-9 bg-surface-container-lowest border border-outline-variant rounded-lg px-2.5 text-body-md text-on-surface placeholder:text-muted/60 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"/>
        <p v-if="editError" class="text-error text-body-sm mb-2">{{ editError }}</p>
        <p v-if="editSuccess" class="text-success-text text-body-sm mb-2">Account updated</p>
        <button :disabled="editSaving" class="w-full h-9 rounded-lg bg-primary text-white text-label-md hover:bg-primary-hover disabled:opacity-50 transition-colors" type="button" @click="saveEdit">
          {{ editSaving ? 'Saving…' : 'Save changes' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import MIcon from '@/components/MIcon.vue'
import { useAccountsStore } from '@/store/accounts'
import { useMailStore } from '@/store/mail'

const router = useRouter()
const accountsStore = useAccountsStore()
const mailStore = useMailStore()

const testingId = ref(null)
const testResult = ref({})
const editing = ref(null)
const editForm = ref({ label: '', imap_host: '', imap_port: 993, smtp_host: '', smtp_port: 587, password: '' })
const editSaving = ref(false)
const editError = ref('')
const editSuccess = ref(false)

function isActive(a) {
  return String(accountsStore.activeId) === String(a.id)
}

function select(a) {
  accountsStore.setActive(String(a.id))
  mailStore.clear()
  router.push('/')
}

async function test(a) {
  testingId.value = a.id
  testResult.value = { ...testResult.value, [a.id]: null }
  const res = await accountsStore.testAccount(a.id)
  testingId.value = null
  testResult.value = {
    ...testResult.value,
    [a.id]: res.success
      ? { success: true, message: 'Connected — IMAP and SMTP are reachable.' }
      : { success: false, message: res.error }
  }
}

async function remove(a) {
  if (!confirm(`Remove ${a.email} from this app? (The mailbox itself is untouched.)`)) return
  await accountsStore.removeAccount(a.id)
}

function editAccount(a) {
  editing.value = a
  editError.value = ''
  editSuccess.value = false
  editForm.value = {
    label: a.label || '',
    imap_host: a.imap_host || '',
    imap_port: a.imap_port || 993,
    smtp_host: a.smtp_host || '',
    smtp_port: a.smtp_port || 587,
    password: '',
  }
}

async function saveEdit() {
  if (!editing.value) return
  editSaving.value = true
  editError.value = ''
  editSuccess.value = false
  const payload = { ...editForm.value }
  if (!payload.password) delete payload.password
  const res = await accountsStore.updateAccount(editing.value.id, payload)
  editSaving.value = false
  if (res.success) {
    editSuccess.value = true
    setTimeout(() => { editing.value = null }, 800)
  } else {
    editError.value = res.error
  }
}

onMounted(() => {
  accountsStore.loadAccounts()
})
</script>
