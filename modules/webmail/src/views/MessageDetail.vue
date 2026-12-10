<template>
  <div class="flex flex-col min-h-screen min-h-[100dvh] pb-safe bg-surface-1">
    <header class="sticky top-0 inset-x-0 z-50 bg-surface-container-lowest/95 backdrop-blur border-b border-divider pt-safe">
      <div class="h-14 px-3 flex items-center justify-between gap-2">
        <div class="flex items-center gap-1 min-w-0 flex-1">
          <button class="w-9 h-9 flex items-center justify-center rounded-md text-muted hover:text-on-surface hover:bg-surface-container transition-colors" type="button" aria-label="Back to inbox" @click="router.push('/')">
            <MIcon name="arrow_back" :size="20" />
          </button>
          <h1 class="text-headline-sm text-on-surface truncate">Message</h1>
        </div>
        <div class="flex items-center gap-0.5 flex-shrink-0">
          <button v-if="m" class="w-9 h-9 flex items-center justify-center rounded-md transition-colors" :class="m.starred ? 'text-warning bg-warning/10' : 'text-muted hover:text-on-surface hover:bg-surface-container'" type="button" :aria-label="m.starred ? 'Unstar message' : 'Star message'" @click="mailStore.toggleStar(m.id)">
            <MIcon name="star" :size="18" :filled="m.starred" />
          </button>
          <div class="relative">
            <button class="w-9 h-9 flex items-center justify-center rounded-md text-muted hover:text-on-surface hover:bg-surface-container transition-colors" type="button" aria-label="Message actions" @click="showMenu = !showMenu">
              <MIcon name="more_vert" :size="18" />
            </button>
            <div v-if="showMenu" class="absolute right-0 top-full mt-1 z-50 min-w-[184px] bg-surface-container-lowest border border-outline-variant rounded-lg shadow-lg p-1 fade-in">
              <button class="w-full h-9 flex items-center gap-2 px-2.5 rounded-md hover:bg-surface-1 text-left" type="button" @click="doReply">
                <MIcon name="reply" :size="16" class="text-muted" />
                <span class="text-label-md text-on-surface">Reply</span>
              </button>
              <button class="w-full h-9 flex items-center gap-2 px-2.5 rounded-md hover:bg-surface-1 text-left" type="button" @click="doForward">
                <MIcon name="forward" :size="16" class="text-muted" />
                <span class="text-label-md text-on-surface">Forward</span>
              </button>
              <div class="h-px bg-divider my-1"></div>
              <button class="w-full h-9 flex items-center gap-2 px-2.5 rounded-md hover:bg-surface-1 text-left" type="button" @click="showSnooze = !showSnooze">
                <MIcon name="schedule" :size="16" class="text-muted" />
                <span class="text-label-md text-on-surface">Snooze</span>
              </button>
              <div v-if="showSnooze" class="ml-3 mb-1 rounded-md bg-surface-1 p-1">
                <button v-for="o in SNOOZE_OPTIONS" :key="o.label" class="w-full text-left px-2 py-1.5 rounded-md hover:bg-surface-container text-label-md text-on-surface" type="button" @click="doSnooze(o.hours)">
                  {{ o.label }}
                </button>
              </div>
              <div class="h-px bg-divider my-1"></div>
              <button class="w-full h-9 flex items-center gap-2 px-2.5 rounded-md hover:bg-surface-1 text-left" type="button" @click="doArchive">
                <MIcon name="archive" :size="16" class="text-muted" />
                <span class="text-label-md text-on-surface">Archive</span>
              </button>
              <button class="w-full h-9 flex items-center gap-2 px-2.5 rounded-md hover:bg-error-container text-left" type="button" @click="doDelete">
                <MIcon name="delete" :size="16" class="text-error" />
                <span class="text-label-md text-error">Delete</span>
              </button>
              <div class="h-px bg-divider my-1"></div>
              <button class="w-full h-9 flex items-center gap-2 px-2.5 rounded-md hover:bg-surface-1 text-left" type="button" @click="toggleReadUnread">
                <MIcon :name="m.unread ? 'draft' : 'mark_email_read'" :size="16" class="text-muted" />
                <span class="text-label-md text-on-surface">{{ m.unread ? 'Mark as read' : 'Mark as unread' }}</span>
              </button>
              <button class="w-full h-9 flex items-center gap-2 px-2.5 rounded-md hover:bg-surface-1 text-left" type="button" @click="printMessage">
                <MIcon name="print" :size="16" class="text-muted" />
                <span class="text-label-md text-on-surface">Print</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </header>

    <main class="flex-1 overflow-y-auto pb-6">
      <div v-if="mailStore.detailLoading" class="px-4 sm:px-6 py-6 space-y-4 max-w-[860px] mx-auto">
        <div class="flex items-center gap-3">
          <div class="w-10 h-10 rounded-full skeleton"></div>
          <div class="flex-1 space-y-2">
            <div class="h-3 skeleton w-1/3"></div>
            <div class="h-3 skeleton w-1/2"></div>
          </div>
        </div>
        <div class="h-5 skeleton w-2/3"></div>
        <div class="space-y-3">
          <div class="h-3 skeleton w-full"></div>
          <div class="h-3 skeleton w-5/6"></div>
          <div class="h-3 skeleton w-4/5"></div>
          <div class="h-3 skeleton w-3/4"></div>
        </div>
      </div>
      <div v-else-if="!m" class="flex flex-col items-center justify-center py-16 text-center px-4">
        <MIcon name="mail_off" :size="40" class="text-muted/40 mb-3"/>
        <span class="text-headline-sm text-on-surface">Message not found</span>
      </div>
      <div v-else class="px-4 sm:px-6 py-5 sm:py-6 fade-in max-w-[860px] mx-auto">
        <div class="flex items-start gap-3 pb-5 border-b border-divider">
          <div class="w-10 h-10 rounded-full bg-primary-tint flex items-center justify-center text-primary font-semibold text-label-lg shrink-0">
            {{ m.senderInitials }}
          </div>
          <div class="min-w-0 flex-1">
            <div class="flex items-start justify-between gap-2">
              <span class="text-label-lg text-on-surface truncate">{{ m.senderName }}</span>
              <span class="text-label-sm text-muted shrink-0">{{ m.time }}</span>
            </div>
            <span class="text-body-sm text-muted block truncate">{{ m.from }}</span>
            <span class="text-body-sm text-muted block truncate">To: {{ m.to || m.accountEmail }}</span>
            <span v-if="m.accountLabel" class="inline-flex items-center mt-1 px-1.5 h-5 rounded-md bg-surface-container text-muted text-[11px]">
              via {{ m.accountLabel }}
            </span>
          </div>
        </div>

        <h1 class="text-[20px] leading-7 font-semibold text-on-surface mt-5 mb-4">{{ m.subject }}</h1>

        <div v-if="remoteInfo.blocked > 0" class="mb-4 px-3 py-2.5 rounded-lg border border-warning/20 bg-warning/10 text-warning-text text-body-sm flex items-center gap-2 flex-wrap">
          <MIcon name="visibility_off" :size="16" />
          <span class="flex-1 min-w-[160px]">{{ remoteInfo.blocked }} remote image{{ remoteInfo.blocked === 1 ? '' : 's' }} blocked to protect your privacy.</span>
          <button class="px-2.5 h-7 rounded-md bg-warning text-white text-[11px] font-semibold hover:opacity-90 transition-opacity" type="button" @click="showImages = true">Load images</button>
        </div>

        <div class="text-body-md text-on-surface leading-relaxed overflow-x-auto email-body" v-html="sanitizedBody"></div>

        <div v-if="m.attachments && m.attachments.length" class="mt-6">
          <div class="text-[11px] leading-4 font-semibold text-muted mb-2">
            {{ m.attachments.length }} attachment{{ m.attachments.length !== 1 ? 's' : '' }}
          </div>
          <div v-for="(a, i) in m.attachments" :key="i" class="border border-divider rounded-lg bg-surface-container-lowest flex items-center justify-between gap-3 px-3 py-2 mb-1.5">
            <div class="flex items-center gap-2.5 min-w-0">
              <div class="w-8 h-8 rounded-md bg-surface-container flex items-center justify-center flex-shrink-0">
                <MIcon :name="a.type === 'pdf' ? 'picture_as_pdf' : 'attach_file'" :size="17"
                  :class="a.type === 'pdf' ? 'text-error' : 'text-muted'" />
              </div>
              <div class="min-w-0">
                <span class="text-label-md text-on-surface truncate block">{{ a.name }}</span>
                <span class="text-[11px] leading-4 text-muted">{{ a.size }}</span>
              </div>
            </div>
            <button class="w-8 h-8 rounded-md flex items-center justify-center text-muted hover:text-on-surface hover:bg-surface-container transition-colors" type="button" aria-label="Download attachment" @click="downloadAttachment(a)">
              <MIcon name="download" :size="17" />
            </button>
          </div>
        </div>

        <div class="flex flex-wrap items-center gap-2 mt-6 pt-5 border-t border-divider">
          <button class="h-9 px-3.5 inline-flex items-center justify-center gap-1.5 rounded-lg bg-primary text-white text-label-md hover:bg-primary-hover transition-colors" type="button" @click="router.push({ path: '/compose', query: { replyTo: m.id } })">
            <MIcon name="reply" :size="16" />
            <span>Reply</span>
          </button>
          <button class="h-9 px-3.5 inline-flex items-center justify-center gap-1.5 rounded-lg border border-outline-variant bg-surface-container-lowest text-on-surface text-label-md hover:bg-surface-1 transition-colors" type="button" @click="router.push({ path: '/compose', query: { replyTo: m.id, all: '1' } })">
            <MIcon name="reply_all" :size="16" />
            <span>Reply all</span>
          </button>
          <button class="h-9 px-3.5 inline-flex items-center justify-center gap-1.5 rounded-lg border border-outline-variant bg-surface-container-lowest text-on-surface text-label-md hover:bg-surface-1 transition-colors" type="button" @click="router.push({ path: '/compose', query: { forward: m.id } })">
            <MIcon name="forward" :size="16" />
            <span>Forward</span>
          </button>
          <div class="ml-auto flex items-center gap-2">
            <button class="h-9 px-3 inline-flex items-center justify-center gap-1.5 rounded-lg text-on-surface-variant text-label-md hover:bg-surface-container transition-colors" type="button" @click="doArchive">
              <MIcon name="archive" :size="16" />
              <span>{{ acting === 'archive' ? 'Archiving…' : 'Archive' }}</span>
            </button>
            <button class="h-9 px-3 inline-flex items-center justify-center gap-1.5 rounded-lg text-error text-label-md hover:bg-error-container transition-colors" type="button" @click="doDelete">
              <MIcon name="delete" :size="16" />
              <span>{{ acting === 'delete' ? 'Deleting…' : 'Delete' }}</span>
            </button>
          </div>
        </div>
        <p v-if="actionError" class="text-error text-body-sm mt-2" role="alert">{{ actionError }}</p>
        <div class="mt-4 flex items-center gap-4 text-body-sm">
          <button v-if="m && !blocked" class="text-muted hover:text-on-surface underline underline-offset-2" type="button" @click="doBlock">
            Block {{ m.from }}
          </button>
          <p v-if="blocked" class="text-muted">Sender blocked — future mail hides from the inbox.</p>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import MIcon from '@/components/MIcon.vue'
import { useMailStore } from '@/store/mail'
import { usePrefs } from '@/store/prefs'
import { sanitizeHtml, blockRemoteContent, hasRemoteContent } from '@/utils/sanitize'
import api from '@/api/client'
import { tap } from '@/utils/native'

const route = useRoute()
const router = useRouter()
const mailStore = useMailStore()
const { prefs, isBlocked, blockSender, snoozeMessage } = usePrefs()

const m = computed(() => mailStore.detail)
const blocked = computed(() => (m.value ? isBlocked(m.value.from) : false))
const acting = ref('')
const actionError = ref('')
const showMenu = ref(false)
const showSnooze = ref(false)
const showImages = ref(false)

const remoteInfo = computed(() => {
  const body = m.value?.body || ''
  if (!body || !prefs.value.blockRemote || showImages.value) return { blocked: 0 }
  if (!hasRemoteContent(body)) return { blocked: 0 }
  return blockRemoteContent(body)
})

const sanitizedBody = computed(() => {
  if (!m.value?.body) return ''
  if (prefs.value.blockRemote && !showImages.value) return remoteInfo.value.html || sanitizeHtml(m.value.body)
  return sanitizeHtml(m.value.body)
})

const SNOOZE_OPTIONS = [
  { label: 'In 1 hour', hours: 1 },
  { label: 'In 4 hours', hours: 4 },
  { label: 'Tomorrow morning', hours: 20 },
  { label: 'Next week', hours: 24 * 7 },
]

function doSnooze(hours) {
  if (!m.value) return
  const until = new Date(Date.now() + hours * 3600 * 1000).toISOString()
  snoozeMessage(m.value.id, until)
  showSnooze.value = false
  showMenu.value = false
  router.push('/')
}

onMounted(() => {
  mailStore.loadDetail(route.params.id)
  document.addEventListener('click', handleOutsideClick)
})

onUnmounted(() => {
  document.removeEventListener('click', handleOutsideClick)
})

function handleOutsideClick(e) {
  if (showMenu.value && !e.target.closest('.relative')) {
    showMenu.value = false
  }
}

watch(() => route.params.id, (id) => {
  if (id) mailStore.loadDetail(id)
})

function withTimeout(promise, ms, label) {
  let timer
  const timeout = new Promise((_, reject) => {
    timer = setTimeout(() => reject(new Error(`${label} timed out`)), ms)
  })
  return Promise.race([promise, timeout]).finally(() => clearTimeout(timer))
}

function doReply() {
  showMenu.value = false
  if (m.value) router.push({ path: '/compose', query: { replyTo: m.value.id } })
}

function doForward() {
  showMenu.value = false
  if (m.value) router.push({ path: '/compose', query: { forward: m.value.id } })
}

async function doArchive() {
  showMenu.value = false
  if (!m.value || acting.value) return
  acting.value = 'archive'
  actionError.value = ''
  try {
    await withTimeout(mailStore.archiveMessage(m.value.id), 60000, 'Archive')
    router.push('/')
  } catch (e) {
    actionError.value = e.response?.data?.detail || e.response?.data?.error || e.message || 'Archive failed'
  } finally {
    acting.value = ''
  }
}

function doBlock() {
  if (!m.value?.from) return
  blockSender(m.value.from)
}

async function doDelete() {
  showMenu.value = false
  if (!m.value || acting.value) return
  if (!window.confirm('Delete this message permanently?')) return
  acting.value = 'delete'
  actionError.value = ''
  try {
    await withTimeout(mailStore.deleteMessage(m.value.id), 60000, 'Delete')
    router.push('/')
  } catch (e) {
    actionError.value = e.response?.data?.detail || e.response?.data?.error || 'Delete failed'
  } finally {
    acting.value = ''
  }
}

function printMessage() {
  showMenu.value = false
  window.print()
}

async function toggleReadUnread() {
  showMenu.value = false
  if (!m.value) return
  try {
    await mailStore.setRead(m.value.id, !!m.value.unread)
  } catch { /* ignore */ }
}

function downloadAttachment(attachment) {
  if (!m.value) return
  api
    .get(`/mail-gateway/messages/${m.value.id}/attachments/${encodeURIComponent(attachment.name)}`, { responseType: 'blob' })
    .then((res) => {
      const url = URL.createObjectURL(res.data)
      const link = document.createElement('a')
      link.href = url
      link.download = attachment.name
      document.body.appendChild(link)
      link.click()
      link.remove()
      setTimeout(() => URL.revokeObjectURL(url), 2000)
    })
    .catch(() => {
      actionError.value = 'Download failed'
    })
}
</script>
