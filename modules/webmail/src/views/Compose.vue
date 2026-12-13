<template>
  <div class="flex flex-col min-h-screen min-h-[100dvh] pb-safe bg-surface-1">
    <header class="sticky top-0 inset-x-0 z-50 bg-surface-container-lowest/95 backdrop-blur border-b border-divider pt-safe">
      <div class="h-14 px-3 max-w-[1080px] mx-auto flex items-center justify-between gap-2">
        <div class="flex items-center gap-1 min-w-0 flex-1">
          <button class="w-9 h-9 flex items-center justify-center rounded-md text-muted hover:text-on-surface hover:bg-surface-container transition-colors" type="button" aria-label="Close compose" @click="cancel">
            <MIcon name="arrow_back" :size="20" />
          </button>
          <h1 class="text-headline-sm text-on-surface truncate">Compose</h1>
          <span class="hidden sm:inline-flex items-center gap-1 text-[11px] leading-4 font-medium text-muted ml-2">
            <MIcon name="lock" :size="12" />
            TLS 1.3
          </span>
        </div>
        <div class="flex items-center gap-0.5 flex-shrink-0">
          <div class="relative">
            <button class="w-9 h-9 flex items-center justify-center rounded-md text-muted hover:text-on-surface hover:bg-surface-container transition-colors" type="button" aria-label="Compose options" @click="showMenu = !showMenu">
              <MIcon name="more_vert" :size="18" />
            </button>
            <div v-if="showMenu" class="absolute right-0 top-full mt-1 z-50 min-w-[184px] bg-surface-container-lowest border border-outline-variant rounded-lg shadow-lg p-1 fade-in">
              <button class="w-full h-9 flex items-center gap-2 px-2.5 rounded-md hover:bg-surface-1 text-left" type="button" @click="insertLink">
                <MIcon name="link" :size="16" class="text-muted" />
                <span class="text-label-md text-on-surface">Insert link</span>
              </button>
              <button class="w-full h-9 flex items-center gap-2 px-2.5 rounded-md hover:bg-surface-1 text-left" type="button" @click="insertImage">
                <MIcon name="image" :size="16" class="text-muted" />
                <span class="text-label-md text-on-surface">Insert image</span>
              </button>
              <button v-if="templates.length" class="w-full h-9 flex items-center gap-2 px-2.5 rounded-md hover:bg-surface-1 text-left" type="button" @click="showTemplates = !showTemplates">
                <MIcon name="description" :size="16" class="text-muted" />
                <span class="text-label-md text-on-surface">Insert template</span>
              </button>
              <div v-if="showTemplates" class="ml-3 mb-1 rounded-md bg-surface-1 p-1 max-h-48 overflow-y-auto">
                <button v-for="t in templates" :key="t.id" class="w-full text-left px-2 py-1.5 rounded-md hover:bg-surface-container" type="button" @click="insertTemplate(t)">
                  <span class="text-label-md text-on-surface block truncate">{{ t.name }}</span>
                  <span v-if="t.subject" class="text-[11px] leading-4 text-muted block truncate">{{ t.subject }}</span>
                </button>
              </div>
              <div class="h-px bg-divider my-1"></div>
              <button class="w-full h-9 flex items-center gap-2 px-2.5 rounded-md hover:bg-surface-1 text-left" type="button" @click="saveDraft">
                <MIcon name="save" :size="16" class="text-muted" />
                <span class="text-label-md text-on-surface">Save draft</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </header>

    <main class="flex-1 flex flex-col w-full max-w-[1080px] mx-auto">
      <div class="px-4 sm:px-6 py-3 flex items-center justify-between gap-3 border-b border-divider bg-surface-container-lowest">
        <div class="flex items-center gap-3 min-w-0">
          <button class="text-error text-label-md hover:bg-error-container px-2.5 h-8 rounded-md transition-colors" type="button" @click="cancel">Discard</button>
          <div class="hidden sm:flex items-center gap-1.5 text-muted text-[11px] leading-4">
            <span class="w-1.5 h-1.5 rounded-full inline-block" :class="draftSaving ? 'bg-warning animate-pulse' : 'bg-success'"></span>
            <span class="truncate">{{ draftSaving ? 'Saving…' : savedStatus }}</span>
          </div>
        </div>
        <button
          class="h-9 px-3.5 rounded-lg bg-primary text-white text-label-md hover:bg-primary-hover transition-colors flex items-center gap-1.5 flex-shrink-0 disabled:opacity-50 disabled:cursor-not-allowed"
          :disabled="sending || !fromAccount"
          type="button"
          @click="send"
        >
          <MIcon :name="sending ? 'sync' : 'send'" :size="16" :class="{ 'animate-spin': sending }" />
          <span>{{ sending ? 'Sending…' : sendLabel }}</span>
        </button>
      </div>

      <div v-if="result" class="mx-4 sm:mx-6 mt-3 px-3 py-2.5 rounded-lg text-body-sm border fade-in flex items-center gap-2"
        :class="result.success ? 'bg-success-tint text-success-text border-success/20' : 'bg-error-container text-on-error-container border-error/20'">
        <MIcon :name="result.success ? 'check_circle' : 'error'" :size="15" />
        <span>{{ result.message }}</span>
      </div>

      <div v-if="!fromAccount" class="mx-4 sm:mx-6 mt-3 px-3 py-2.5 rounded-lg bg-error-container text-on-error-container text-body-sm">
        No account connected. <button class="underline font-semibold" type="button" @click="router.push('/accounts/add')">Add one first.</button>
      </div>

      <div class="px-4 sm:px-6 py-4">
        <div class="rounded-lg border border-divider bg-surface-container-lowest divide-y divide-divider">
          <!-- From (account picker) -->
          <div class="relative">
            <div class="flex items-center justify-between gap-3 px-3 min-h-11">
              <div class="flex items-center gap-3 min-w-0">
                <span class="text-body-sm text-muted w-12 flex-shrink-0">From</span>
                <div class="flex items-center gap-2 min-w-0 flex-wrap">
                  <span class="text-label-md text-on-surface truncate">{{ fromAccount?.email || '—' }}</span>
                  <span v-if="fromAccount" class="bg-surface-container text-muted text-[11px] leading-4 px-1.5 h-5 rounded-md flex items-center flex-shrink-0">{{ fromAccount.label }}</span>
                </div>
              </div>
              <button class="w-7 h-7 rounded-md flex items-center justify-center text-muted hover:bg-surface-container flex-shrink-0" type="button" aria-label="Choose sender account" @click="showFrom = !showFrom">
                <MIcon name="expand_more" :size="16" class="transition-transform" :class="{ 'rotate-180': showFrom }"/>
              </button>
            </div>
            <div v-if="showFrom" class="mx-3 mb-2 border border-divider rounded-md bg-surface-container-lowest shadow-lg p-1 fade-in">
              <button
                v-for="a in accountsStore.accounts"
                :key="a.id"
                class="w-full min-h-8 flex items-center gap-2 px-2 py-1.5 rounded-md hover:bg-surface-1 text-left"
                type="button"
                @click="fromId = String(a.id); showFrom = false"
              >
                <div class="w-5 h-5 rounded-full bg-primary-tint flex items-center justify-center text-primary text-[10px] font-semibold shrink-0">{{ (a.label || a.email)[0].toUpperCase() }}</div>
                <span class="flex-1 min-w-0 text-label-md text-on-surface truncate">{{ a.email }}</span>
                <MIcon v-if="String(fromId) === String(a.id)" name="check" :size="16" class="text-primary"/>
              </button>
            </div>
          </div>

          <!-- To -->
          <div class="flex items-center justify-between gap-2 px-3 py-1.5 min-h-11">
            <div class="flex items-center gap-3 min-w-0 flex-1 flex-wrap">
              <span class="text-body-sm text-muted w-12 flex-shrink-0">To</span>
              <div v-for="(r, i) in recipients" :key="i" class="bg-primary-tint text-primary flex items-center gap-1 pl-2 pr-1 h-6 rounded-md inline-flex">
                <span class="text-[11px] leading-4 font-medium truncate max-w-[170px]">{{ r }}</span>
                <button class="w-4 h-4 rounded flex items-center justify-center hover:bg-primary/10" type="button" aria-label="Remove recipient" @click="removeRecipient(i)">
                  <MIcon name="close" :size="12" />
                </button>
              </div>
              <input
                v-model="toInput"
                class="flex-1 min-w-[80px] bg-transparent text-body-md text-on-surface focus:outline-none placeholder:text-muted/60 py-1"
                placeholder="name@example.com"
                type="text"
                @keydown.enter.prevent="addRecipient"
                @keydown.tab.prevent="addRecipient"
              />
            </div>
            <button class="text-primary text-[11px] leading-4 font-semibold px-2 h-7 rounded-md hover:bg-primary-tint flex-shrink-0" type="button" @click="showCc = !showCc">Cc/Bcc</button>
          </div>

          <div v-if="showCc" class="fade-in">
            <div class="flex items-center gap-3 px-3 min-h-10 border-t border-divider">
              <span class="text-body-sm text-muted w-12 flex-shrink-0">Cc</span>
              <input v-model="cc" class="w-full h-10 bg-transparent text-body-md text-on-surface focus:outline-none placeholder:text-muted/60" placeholder="Add carbon copy recipients…" type="text"/>
            </div>
            <div class="flex items-center gap-3 px-3 min-h-10 border-t border-divider">
              <span class="text-body-sm text-muted w-12 flex-shrink-0">Bcc</span>
              <input v-model="bcc" class="w-full h-10 bg-transparent text-body-md text-on-surface focus:outline-none placeholder:text-muted/60" placeholder="Add blind carbon copy recipients…" type="text"/>
            </div>
          </div>

          <div class="flex items-center gap-3 px-3 min-h-11">
            <span class="text-body-sm text-muted w-12 flex-shrink-0">Subject</span>
            <input v-model="subject" class="w-full h-11 bg-transparent text-body-md text-on-surface focus:outline-none placeholder:text-muted/60" type="text" placeholder="Subject"/>
          </div>
        </div>

        <div class="mt-3">
          <div class="rounded-lg border border-divider bg-surface-container-lowest p-4 min-h-[260px] flex flex-col focus-within:border-primary focus-within:ring-2 focus-within:ring-primary/20">
            <div
              ref="bodyEl"
              contenteditable="true"
              role="textbox"
              aria-multiline="true"
              aria-label="Message body"
              class="text-body-md text-on-surface leading-relaxed focus:outline-none cursor-text select-text flex-1"
              data-placeholder="Write your message…"
            ></div>
            <p v-if="sigPreview" class="mt-3 pt-3 border-t border-divider text-body-sm text-muted whitespace-pre-line">— {{ sigPreview }}</p>
          </div>
        </div>
      </div>

      <div class="px-4 sm:px-6 pb-4">
        <input ref="fileEl" type="file" multiple class="hidden" @change="onFiles"/>
        <div v-if="attachments.length" class="text-[11px] leading-4 font-semibold text-muted mb-2">{{ attachments.length }} file{{ attachments.length !== 1 ? 's' : '' }} attached</div>
        <div v-for="(a, i) in attachments" :key="i" class="border border-divider rounded-lg bg-surface-container-lowest flex items-center justify-between gap-3 px-3 py-2 mb-1.5">
          <div class="flex items-center gap-2.5 min-w-0">
            <div class="w-8 h-8 rounded-md bg-surface-container flex items-center justify-center flex-shrink-0">
              <MIcon :name="a.filename.toLowerCase().endsWith('.pdf') ? 'picture_as_pdf' : 'attach_file'" :size="17" :class="a.filename.toLowerCase().endsWith('.pdf') ? 'text-error' : 'text-muted'" />
            </div>
            <div class="min-w-0">
              <span class="text-label-md text-on-surface truncate block">{{ a.filename }}</span>
              <span class="text-[11px] leading-4 text-muted">{{ a.sizeLabel }}</span>
            </div>
          </div>
          <button class="w-7 h-7 rounded-md flex items-center justify-center text-muted hover:text-error hover:bg-error-container transition-colors flex-shrink-0" type="button" aria-label="Remove attachment" @click="removeAttachment(i)">
            <MIcon name="close" :size="16" />
          </button>
        </div>
        <button class="mt-1 inline-flex items-center gap-1.5 h-8 text-primary text-label-md px-2.5 rounded-md hover:bg-primary-tint transition-colors" type="button" @click="fileEl?.click()">
          <MIcon name="attach_file" :size="16" />
          <span>Attach file</span>
        </button>
      </div>

      <div class="sticky bottom-0 z-30 px-4 sm:px-6 py-2 bg-surface-container-lowest/95 backdrop-blur border-t border-divider">
        <div class="flex items-center justify-between gap-2 overflow-x-auto">
          <div class="flex items-center gap-0.5 flex-shrink-0">
            <button class="w-8 h-8 rounded-md flex items-center justify-center text-on-surface-variant hover:text-on-surface hover:bg-surface-container transition-colors" title="Bold" type="button" @click="exec('bold')">
              <MIcon name="format_bold" :size="16" />
            </button>
            <button class="w-8 h-8 rounded-md flex items-center justify-center text-on-surface-variant hover:text-on-surface hover:bg-surface-container transition-colors" title="Italic" type="button" @click="exec('italic')">
              <MIcon name="format_italic" :size="16" />
            </button>
            <button class="w-8 h-8 rounded-md flex items-center justify-center text-on-surface-variant hover:text-on-surface hover:bg-surface-container transition-colors" title="Underline" type="button" @click="exec('underline')">
              <MIcon name="format_underlined" :size="16" />
            </button>
            <button class="w-8 h-8 rounded-md flex items-center justify-center text-on-surface-variant hover:text-on-surface hover:bg-surface-container transition-colors" title="Strikethrough" type="button" @click="exec('strikeThrough')">
              <MIcon name="strikethrough_s" :size="16" />
            </button>
            <button class="w-8 h-8 rounded-md flex items-center justify-center text-on-surface-variant hover:text-on-surface hover:bg-surface-container transition-colors" title="Bullet list" type="button" @click="exec('insertUnorderedList')">
              <MIcon name="format_list_bulleted" :size="16" />
            </button>
            <button class="w-8 h-8 rounded-md flex items-center justify-center text-on-surface-variant hover:text-on-surface hover:bg-surface-container transition-colors" title="Numbered list" type="button" @click="exec('insertOrderedList')">
              <MIcon name="format_list_numbered" :size="16" />
            </button>
          </div>
          <div class="flex items-center gap-0.5 flex-shrink-0">
            <button class="w-8 h-8 rounded-md flex items-center justify-center text-on-surface-variant hover:text-on-surface hover:bg-surface-container transition-colors" title="Attach file" type="button" @click="fileEl?.click()">
              <MIcon name="attach_file" :size="16" />
            </button>
            <span class="h-6 px-2 ml-1 rounded-md flex items-center gap-1 bg-surface-container text-muted text-[11px] leading-4 font-medium">
              <MIcon name="lock" :size="12" />
              TLS
            </span>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import MIcon from '@/components/MIcon.vue'
import { useAccountsStore } from '@/store/accounts'
import { useMailStore } from '@/store/mail'
import { usePrefs } from '@/store/prefs'
import { tap, successHaptic, errorHaptic } from '@/utils/native'

const route = useRoute()
const router = useRouter()
const accountsStore = useAccountsStore()
const mailStore = useMailStore()

const fromId = ref(null)
const showFrom = ref(false)
const showMenu = ref(false)
const recipients = ref([])
const toInput = ref('')
const cc = ref('')
const bcc = ref('')
const subject = ref('')
const showCc = ref(false)
const attachments = ref([])
const sending = ref(false)
const sendLabel = ref('Send')
const result = ref(null)
const savedStatus = ref('Draft saved locally')
const draftSaving = ref(false)
const bodyEl = ref(null)
const fileEl = ref(null)

let draftTimer = null
let lastDraftContent = ''

const fromAccount = computed(() =>
  accountsStore.accounts.find(a => String(a.id) === String(fromId.value)) || null
)

const { signatureFor } = usePrefs()
const { prefs } = usePrefs()
const templates = computed(() => prefs.value.templates || [])
const showTemplates = ref(false)
const sigPreview = computed(() => (fromAccount.value ? signatureFor(fromAccount.value.id) : ''))

function insertTemplate(t) {
  showTemplates.value = false
  showMenu.value = false
  if (!t) return
  if (!subject.value.trim() && t.subject) subject.value = t.subject
  bodyEl.value?.focus()
  const text = (bodyEl.value?.textContent || '').trim() ? `\n\n${t.body}` : t.body
  if (!document.execCommand('insertText', false, text)) {
    bodyEl.value.innerHTML += `<p>${t.body.replace(/\n/g, '<br>')}</p>`
  }
}

function addRecipient() {
  const val = toInput.value.trim().replace(/,+$/, '')
  if (val && /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(val)) {
    recipients.value.push(val)
    toInput.value = ''
  } else if (val) {
    result.value = { success: false, message: `"${val}" is not a valid email address.` }
  }
}

function removeRecipient(i) { recipients.value.splice(i, 1) }

function onFiles(e) {
  const files = Array.from(e.target.files || [])
  for (const f of files) {
    if (f.size > 9 * 1024 * 1024) {
      result.value = { success: false, message: `"${f.name}" exceeds 9 MB and was skipped.` }
      continue
    }
    const reader = new FileReader()
    reader.onload = () => {
      const base64 = String(reader.result).split(',')[1] || ''
      attachments.value.push({ filename: f.name, content_type: f.type || 'application/octet-stream', content: base64, sizeLabel: humanSize(f.size) })
    }
    reader.readAsDataURL(f)
  }
  e.target.value = ''
}

function humanSize(n) {
  if (n < 1024) return `${n} B`
  if (n < 1024 * 1024) return `${(n / 1024).toFixed(0)} KB`
  return `${(n / 1024 / 1024).toFixed(1)} MB`
}

function removeAttachment(i) { attachments.value.splice(i, 1) }

function exec(cmd, value = null) {
  bodyEl.value?.focus()
  document.execCommand(cmd, false, value)
}

function insertLink() {
  showMenu.value = false
  const url = prompt('Enter URL:', 'https://')
  if (url) exec('createLink', url)
}

function insertImage() {
  showMenu.value = false
  const url = prompt('Enter image URL:', 'https://')
  if (url) exec('insertImage', url)
}

function getHtml() { return bodyEl.value?.innerHTML || '' }
function getText() {
  const div = document.createElement('div')
  div.innerHTML = getHtml()
  return (div.textContent || '').trim()
}

function splitAddresses(str) {
  return str.split(/[,;]/).map(s => s.trim()).filter(Boolean)
}

function hasDraftContent() {
  const html = getHtml()
  const text = getText()
  return text.length > 0 || recipients.value.length > 0 || subject.value.length > 0 || attachments.value.length > 0
}

function saveDraft() {
  showMenu.value = false
  if (!hasDraftContent()) {
    savedStatus.value = 'No content to save'
    setTimeout(() => { savedStatus.value = '' }, 2000)
    return
  }
  draftSaving.value = true
  const draft = {
    fromId: fromId.value,
    recipients: recipients.value,
    toInput: toInput.value,
    cc: cc.value,
    bcc: bcc.value,
    subject: subject.value,
    bodyHtml: getHtml(),
    attachments: attachments.value,
    savedAt: new Date().toISOString()
  }
  try {
    localStorage.setItem('scopemail_draft', JSON.stringify(draft))
    lastDraftContent = JSON.stringify(draft)
    savedStatus.value = 'Draft saved locally'
    result.value = { success: true, message: 'Draft saved locally on this device.' }
  } catch (e) {
    savedStatus.value = 'Failed to save'
  } finally {
    draftSaving.value = false
    setTimeout(() => { result.value = null }, 2000)
  }
}

function loadDraft() {
  try {
    const saved = localStorage.getItem('scopemail_draft')
    if (!saved) return
    const draft = JSON.parse(saved)
    if (draft.fromId) fromId.value = draft.fromId
    if (draft.recipients) recipients.value = draft.recipients
    if (draft.toInput) toInput.value = draft.toInput
    if (draft.cc) { cc.value = draft.cc; showCc.value = true }
    if (draft.bcc) bcc.value = draft.bcc
    if (draft.subject) subject.value = draft.subject
    if (draft.bodyHtml && bodyEl.value) bodyEl.value.innerHTML = draft.bodyHtml
    if (draft.attachments) attachments.value = draft.attachments
    lastDraftContent = JSON.stringify(draft)
  } catch { /* ignore */ }
}

function autoSaveDraft() {
  const current = JSON.stringify({
    fromId: fromId.value,
    recipients: recipients.value,
    toInput: toInput.value,
    cc: cc.value,
    bcc: bcc.value,
    subject: subject.value,
    bodyHtml: getHtml(),
    attachments: attachments.value
  })
  if (current !== lastDraftContent) {
    draftSaving.value = true
    try {
      localStorage.setItem('scopemail_draft', current)
      lastDraftContent = current
      savedStatus.value = 'Draft saved locally'
    } catch { /* ignore */ }
    setTimeout(() => { draftSaving.value = false }, 500)
  }
}

function setupAutoSave() {
  if (draftTimer) clearInterval(draftTimer)
  draftTimer = setInterval(autoSaveDraft, 5000)
}

function clearDraft() {
  localStorage.removeItem('scopemail_draft')
  lastDraftContent = ''
}

async function send() {
  if (sending.value || !fromAccount.value) return
  tap()
  const allTo = [...recipients.value, ...splitAddresses(toInput.value), ...splitAddresses(cc.value), ...splitAddresses(bcc.value)]
  if (allTo.length === 0) {
    result.value = { success: false, message: 'Add at least one recipient.' }
    return
  }
  if (!subject.value.trim()) {
    result.value = { success: false, message: 'Subject is required.' }
    return
  }
  sending.value = true
  try {
    const sig = usePrefs().signatureFor(fromAccount.value.id)
    let text = getText()
    let html = getHtml()
    if (sig && !text.includes(sig)) {
      text = `${text}\n\n-- \n${sig}`
      const esc = sig.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/\n/g, '<br/>')
      html = `${html}<br/><br/>-- <br/>${esc}`
    }
    const data = await mailStore.send(fromAccount.value.id, {
      to: [...recipients.value, ...splitAddresses(toInput.value)],
      cc: splitAddresses(cc.value),
      bcc: splitAddresses(bcc.value),
      subject: subject.value,
      body_text: text,
      body_html: html,
      attachments: attachments.value.map(({ filename, content_type, content }) => ({ filename, content_type, content })),
      in_reply_to: ''
    })
    if (data?.success) {
      successHaptic()
      result.value = { success: true, message: data.detail || `Sent via ${fromAccount.value.email}.` }
      sendLabel.value = 'Sent ✓'
      savedStatus.value = 'Sent'
      clearDraft()
      setTimeout(() => router.push('/'), 1200)
    } else {
      errorHaptic()
      result.value = { success: false, message: data?.detail || data?.error || 'Send failed.' }
      sending.value = false
    }
  } catch (e) {
    errorHaptic()
    sending.value = false
    const d = e.response?.data || {}
    result.value = { success: false, message: d.detail || d.error || e.message || 'Send failed' }
  }
}

function cancel() {
  if (hasDraftContent() && !window.confirm('Discard this draft?')) return
  clearDraft()
  router.push('/')
}

async function initFromRoute() {
  const replyId = route.query.replyTo
  const fwdId = route.query.forward
  const replyAll = route.query.all === '1'
  const target = replyId || fwdId
  recipients.value = []
  cc.value = ''
  subject.value = ''
  if (bodyEl.value) bodyEl.value.innerHTML = ''
  if (target) {
    const d = await mailStore.loadDetail(target)
    if (d) {
      if (replyId) {
        recipients.value = d.from ? [d.from.match(/[\w.+-]+@[\w-]+\.[\w.]+/)?.[0] || d.from] : []
        if (replyAll) {
          const self = (fromAccount.value?.email || '').toLowerCase()
          const others = [...splitAddresses(d.to), ...splitAddresses(d.cc)]
            .map(a => a.trim()).filter(a => a && a.toLowerCase() !== self)
          cc.value = [...new Set(others)].join(', ')
          showCc.value = true
        }
        subject.value = d.subject?.startsWith('Re:') ? d.subject : 'Re: ' + (d.subject || '')
        if (bodyEl.value) bodyEl.value.innerHTML = `<p><br/></p><p><br/></p><p>On ${d.dateFull || ''}, ${d.senderName} wrote:</p><blockquote style="border-left:2px solid #c4c5d5;padding-left:12px;color:#444653">${d.body}</blockquote>`
      } else {
        subject.value = d.subject?.startsWith('Fwd:') ? d.subject : 'Fwd: ' + (d.subject || '')
        if (bodyEl.value) bodyEl.value.innerHTML = `<p><br/></p><p>---------- Forwarded message ----------</p><p><strong>From:</strong> ${d.senderName}<br/><strong>Date:</strong> ${d.dateFull || ''}<br/><strong>Subject:</strong> ${d.subject || ''}</p>${d.body}`
      }
    }
  }
}

onMounted(async () => {
  await accountsStore.loadAccounts()
  const active = accountsStore.activeAccount
  fromId.value = active ? String(active.id) : (accountsStore.accounts[0] ? String(accountsStore.accounts[0].id) : null)
  if (!route.query.replyTo && !route.query.forward) {
    loadDraft()
  }
  await initFromRoute()
  setupAutoSave()
  document.addEventListener('click', handleOutsideClick)
})

function handleOutsideClick(e) {
  if (showMenu.value && !e.target.closest('.relative')) {
    showMenu.value = false
  }
}

onUnmounted(() => {
  if (draftTimer) clearInterval(draftTimer)
  document.removeEventListener('click', handleOutsideClick)
})

watch(() => [route.query.replyTo, route.query.forward, route.query.all], initFromRoute)
</script>
