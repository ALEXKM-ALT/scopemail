<template>
  <div class="flex flex-col w-full relative" @touchstart="onTouchStart" @touchmove="onTouchMove" @touchend="onTouchEnd">
    <!-- Pull to refresh indicator -->
    <div v-if="pullDistance > 0" class="w-full flex items-center justify-center py-2 text-muted ptr-indicator" :style="{ transform: `translateY(${Math.min(pullDistance * 0.5, 40)}px)` }">
      <MIcon :name="pullRefreshing ? 'sync' : 'arrow_downward'" :size="18" :class="{ 'animate-spin': pullRefreshing }" />
      <span class="text-body-sm ml-1">{{ pullRefreshing ? 'Refreshing…' : pullDistance > 80 ? 'Release to refresh' : 'Pull to refresh' }}</span>
    </div>

    <!-- Sync status -->
    <div v-if="pullDistance === 0" class="w-full flex items-center justify-center py-1.5 text-muted gap-1.5" aria-live="polite">
      <MIcon :name="(syncing || mailStore.loading) ? 'sync' : 'check_circle'" :size="14" :class="{ 'animate-spin': syncing || mailStore.loading }"/>
      <span class="text-[11px] leading-4 font-medium">{{ syncing ? 'Syncing…' : syncText }}</span>
    </div>

    <!-- Account switcher + quick stat -->
    <div class="px-4 sm:px-6 mb-3 flex items-center justify-between gap-3 relative">
      <button class="group h-9 flex items-center gap-2 rounded-lg border border-outline-variant bg-surface-container-lowest px-2.5 transition-colors hover:bg-surface-1" type="button" @click="showSwitcher = !showSwitcher">
        <div class="relative w-5 h-5 rounded-full bg-primary flex items-center justify-center text-on-primary text-[10px] font-semibold">
          {{ switcherLabel[0] || 'A' }}
          <span class="absolute -bottom-0.5 -right-0.5 w-2 h-2 rounded-full bg-success ring-1 ring-surface-container-lowest"></span>
        </div>
        <span class="text-label-md text-on-surface truncate max-w-[150px]">{{ switcherLabel }}</span>
        <MIcon name="expand_more" :size="16" class="text-muted transition-transform" :class="{ 'rotate-180': showSwitcher }"/>
      </button>
      <div class="h-5 flex items-center gap-1.5 rounded-pill bg-primary-tint px-2">
        <span class="w-1.5 h-1.5 rounded-full bg-primary"></span>
        <span class="text-[11px] leading-4 font-semibold text-primary">{{ mailStore.unreadCount }} unread</span>
      </div>

      <!-- Switcher dropdown -->
      <div v-if="showSwitcher" class="absolute top-full left-4 mt-1 z-50 min-w-[240px] max-w-[300px] bg-surface-container-lowest border border-outline-variant rounded-lg shadow-lg p-1 fade-in">
        <button class="w-full h-9 flex items-center gap-2 px-2.5 rounded-md hover:bg-surface-1 text-left" type="button" @click="pickAccount('all')">
          <MIcon name="all_inbox" :size="18" class="text-muted"/>
          <span class="flex-1 text-label-md text-on-surface">All inboxes</span>
          <MIcon v-if="accountsStore.unified" name="check" :size="16" class="text-primary"/>
        </button>
        <div class="h-px bg-divider my-1"></div>
        <button
          v-for="a in accountsStore.accounts"
          :key="a.id"
          class="w-full min-h-9 flex items-center gap-2 px-2.5 py-1.5 rounded-md hover:bg-surface-1 text-left"
          type="button"
          @click="pickAccount(String(a.id))"
        >
          <div class="w-6 h-6 rounded-full bg-primary flex items-center justify-center text-on-primary text-[10px] font-semibold shrink-0">
            {{ (a.label || a.email || '?')[0].toUpperCase() }}
          </div>
          <span class="flex-1 min-w-0">
            <span class="text-label-md text-on-surface block truncate">{{ a.label }}</span>
            <span class="text-[11px] leading-4 text-muted block truncate">{{ a.email }}</span>
          </span>
          <MIcon v-if="String(accountsStore.activeId) === String(a.id)" name="check" :size="16" class="text-primary"/>
        </button>
        <div class="h-px bg-divider my-1"></div>
        <button class="w-full h-9 flex items-center gap-2 px-2.5 rounded-md hover:bg-surface-1 text-left" type="button" @click="router.push('/accounts')">
          <MIcon name="manage_accounts" :size="18" class="text-muted"/>
          <span class="text-label-md text-on-surface">Manage accounts</span>
        </button>
      </div>
    </div>

    <!-- No accounts empty state -->
    <div v-if="accountsStore.loaded && accountsStore.accounts.length === 0" class="px-4 sm:px-6">
      <div class="max-w-sm mx-auto text-center pt-10">
        <p class="font-headline-sm text-headline-sm text-on-surface mb-1">Inbox</p>
        <p class="text-body-md text-on-surface-variant mb-2">Mailbox unavailable.</p>
        <p class="text-body-sm text-on-surface-variant mb-5">Contact your administrator if this continues.</p>
      </div>
    </div>

    <template v-else>
      <!-- Search bar -->
      <div class="px-4 sm:px-6 mb-3">
        <div class="relative flex items-center w-full h-9 rounded-lg border border-outline-variant bg-surface-container-lowest overflow-hidden focus-within:border-primary focus-within:ring-2 focus-within:ring-primary/20">
          <MIcon name="search" :size="18" class="text-muted pl-2.5 pointer-events-none"/>
          <input
            ref="searchInput"
            v-model="query"
            aria-label="Search messages"
            class="w-full h-full bg-transparent px-2 pr-10 text-body-md text-on-surface placeholder:text-muted/70 focus:outline-none"
            placeholder="Search messages, senders, or attachments…"
            type="text"
            @input="onSearch"
          />
          <button v-if="query" aria-label="Clear search" class="absolute right-1 w-7 h-7 rounded-md flex items-center justify-center text-muted hover:text-on-surface hover:bg-surface-container transition-colors" type="button" @click="query = ''; onSearch()">
            <MIcon name="close" :size="16"/>
          </button>
          <button v-else aria-label="Refresh" title="Refresh" class="absolute right-1 w-7 h-7 rounded-md flex items-center justify-center text-muted hover:text-on-surface hover:bg-surface-container transition-colors" type="button" @click="refresh">
            <MIcon name="refresh" :size="16"/>
          </button>
        </div>
      </div>

      <!-- Filter chips -->
      <div class="w-full overflow-x-auto no-scrollbar mb-4 pl-4 sm:pl-6 pr-4">
        <div class="flex items-center gap-2 whitespace-nowrap pb-1">
          <button
            v-for="chip in chips"
            :key="chip.key"
            class="h-7 px-2.5 rounded-pill border text-[11px] leading-4 font-semibold transition-colors flex items-center gap-1.5"
            :class="activeFilter === chip.key
              ? 'bg-primary-tint border-primary/20 text-primary'
              : 'bg-surface-container-lowest border-outline-variant text-on-surface-variant hover:bg-surface-1'"
            type="button"
            @click="setFilter(chip.key)"
          >
            <span v-if="chip.key === 'unread'" class="w-1.5 h-1.5 rounded-full bg-primary inline-block"></span>
            <MIcon v-else-if="chip.icon" :name="chip.icon" :size="13" :class="chip.iconColor || ''" :filled="true" />
            <span>{{ chip.label }}</span>
            <span v-if="chip.count !== undefined" class="font-mono text-[11px]">{{ chip.count }}</span>
          </button>
        </div>
      </div>

      <!-- Error -->
      <div v-if="mailStore.error" class="mx-4 sm:mx-6 mb-3 px-3 py-2.5 rounded-lg bg-error-container text-on-error-container text-body-sm fade-in">
        {{ mailStore.error }}
      </div>

      <!-- Messages list -->
      <div class="px-4 sm:px-6 flex flex-col gap-2 pb-24 lg:pb-8 max-w-[1280px] w-full mx-auto">
        <div v-if="notice" class="px-3 py-2.5 rounded-lg bg-primary-tint text-on-surface text-body-sm fade-in flex items-center gap-2">
          <MIcon name="notifications" :size="16" />
          <span class="flex-1">{{ notice }}</span>
          <button v-if="noticeAction" class="px-2.5 h-7 rounded-md bg-primary text-white text-[11px] font-semibold hover:bg-primary-hover transition-colors shrink-0" type="button" @click="runNoticeAction">{{ noticeAction.label }}</button>
        </div>
        <div v-if="hiddenCount > 0" class="text-center text-body-sm text-muted">
          {{ hiddenCount }} hidden from blocked senders · manage in Settings
        </div>
        <div v-if="mailStore.loading" class="space-y-2 py-4">
          <div v-for="i in 5" :key="i" class="bg-surface-container-lowest border border-divider rounded-lg p-3">
            <div class="flex items-center gap-3">
              <div class="w-9 h-9 rounded-full skeleton"></div>
              <div class="flex-1 space-y-2">
                <div class="h-3 skeleton w-1/4"></div>
                <div class="h-3 skeleton w-1/3"></div>
              </div>
              <div class="h-3 skeleton w-16"></div>
            </div>
            <div class="mt-3 space-y-2">
              <div class="h-3 skeleton w-3/4"></div>
              <div class="h-3 skeleton w-1/2"></div>
            </div>
          </div>
        </div>
        <div v-else-if="filtered.length === 0" class="flex flex-col items-center justify-center py-16 text-center">
          <MIcon name="inbox" :size="40" class="text-muted/40 mb-3" />
          <span class="text-headline-sm text-on-surface">{{ emptyTitle }}</span>
          <span class="text-body-sm text-muted mt-1">{{ emptySubtitle }}</span>
        </div>
        <template v-else v-for="t in threads" :key="t.key">
          <template v-if="t.count === 1">
          <MessageCard
            :m="t.latest"
            @open="openMessage"
            @star="mailStore.toggleStar"
            @archive="handleArchive"
            @snooze="handleSnooze"
          />
          <button v-if="activeFilter === 'snoozed'" class="mt-1 ml-1 inline-flex items-center gap-1 px-2.5 h-7 rounded-md border border-outline-variant bg-surface-container-lowest text-on-surface-variant text-[11px] font-semibold hover:bg-surface-1 transition-colors" type="button" @click="unsnooze(t.latest.id)">
            <MIcon name="alarm_off" :size="13" />
            <span>Unsnooze</span>
          </button>
          </template>
          <div v-else class="relative overflow-hidden rounded-lg border border-divider bg-surface-container-lowest">
            <button class="w-full flex items-center gap-3 p-3 text-left hover:bg-surface-1 transition-colors" type="button" @click="toggleThread(t.key)">
              <span class="w-8 h-8 rounded-full bg-primary-tint flex items-center justify-center text-primary text-[12px] font-semibold shrink-0">{{ t.count }}</span>
              <span class="flex-1 min-w-0">
                <span class="block truncate text-label-lg text-on-surface">{{ t.senders.slice(0, 3).join(', ') }}<span v-if="t.senders.length > 3"> +{{ t.senders.length - 3 }}</span></span>
                <span class="block truncate text-body-md text-on-surface">{{ t.latest.subject }}</span>
                <span class="block truncate text-body-sm text-muted">{{ t.latest.snippet }}</span>
              </span>
              <span class="flex flex-col items-end gap-1 shrink-0">
                <span class="text-label-sm" :class="t.unread ? 'text-primary font-semibold' : 'text-muted'">{{ t.latest.time }}</span>
                <span v-if="t.unread" class="text-[10px] leading-4 font-semibold text-primary bg-primary-tint rounded-pill px-1.5">{{ t.unread }} new</span>
                <MIcon name="expand_more" :size="16" class="text-muted transition-transform" :class="{ 'rotate-180': expandedThread === t.key }" />
              </span>
            </button>
            <div v-if="expandedThread === t.key" class="px-2 pb-2 flex flex-col gap-2 border-t border-divider pt-2">
              <MessageCard
                v-for="m in t.messages"
                :key="m.id"
                :m="m"
                @open="openMessage"
                @star="mailStore.toggleStar"
                @archive="handleArchive"
                @snooze="handleSnooze"
              />
            </div>
          </div>
        </template>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import MIcon from '@/components/MIcon.vue'
import MessageCard from '@/components/MessageCard.vue'
import { useAccountsStore } from '@/store/accounts'
import { useMailStore } from '@/store/mail'
import { usePrefs } from '@/store/prefs'
import { tap, successHaptic, errorHaptic } from '@/utils/native'

const router = useRouter()
const route = useRoute()
const accountsStore = useAccountsStore()
const mailStore = useMailStore()
const { prefs, isBlocked, isSnoozed, unsnoozeMessage, pruneSnoozed, snoozeMessage } = usePrefs()

const query = ref('')
const searchInput = ref(null)
const activeFilter = ref('all')
const syncing = ref(false)
const lastSync = ref(null)
const syncText = ref('Not synced yet')
const showSwitcher = ref(false)
const notice = ref('')
const noticeAction = ref(null)
let noticeTimer = null
let searchTimer = null
let autoTimer = null

function flashNotice(text, action = null, ms = 4000) {
  notice.value = text
  noticeAction.value = action
  clearTimeout(noticeTimer)
  noticeTimer = setTimeout(() => { notice.value = ''; noticeAction.value = null }, ms)
}

function runNoticeAction() {
  try { noticeAction.value?.run?.() } finally { notice.value = ''; noticeAction.value = null }
}

// Quick-snooze from the list: until tomorrow 8am local. Full options
// live in the message detail menu. Undo offered inline.
function handleSnooze(id) {
  tap()
  const wake = new Date()
  wake.setDate(wake.getDate() + 1)
  wake.setHours(8, 0, 0, 0)
  mailStore.messages = mailStore.messages.filter(m => String(m.id) !== String(id))
  snoozeMessage(id, wake.toISOString())
  flashNotice('Snoozed until tomorrow morning', { label: 'Undo', run: () => unsnoozeMessage(id) })
}

function stampSync() {
  lastSync.value = new Date()
  syncText.value = `Synced ${lastSync.value.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' })} · manual`
}

// Pull to refresh state
const pullDistance = ref(0)
const pullRefreshing = ref(false)
let pullStartY = 0
let pullStarted = false

const switcherLabel = computed(() => {
  if (folderName.value.toUpperCase() !== 'INBOX') {
    const f = folderName.value.toLowerCase()
    return f.charAt(0).toUpperCase() + f.slice(1)
  }
  if (accountsStore.unified) return 'All inboxes'
  return accountsStore.activeAccount?.label || accountsStore.activeAccount?.email || 'Inbox'
})

const visible = computed(() => mailStore.messages.filter(m => !isBlocked(m.from) && !isSnoozed(m.id)))
const hiddenCount = computed(() => mailStore.messages.length - visible.value.length - snoozedMessages.value.length)
const snoozedMessages = computed(() => mailStore.messages.filter(m => isSnoozed(m.id)))

const chips = computed(() => [
  { key: 'all', label: folderName.value.toUpperCase() !== 'INBOX' ? switcherLabel.value : (accountsStore.unified ? 'All' : 'Inbox'), count: visible.value.length },
  { key: 'unread', label: 'Unread', count: visible.value.filter(m => m.unread).length },
  { key: 'snoozed', label: 'Snoozed', icon: 'schedule', count: snoozedMessages.value.length },
  { key: 'attach', label: 'Attachments', icon: 'attach_file', count: visible.value.filter(m => m.has_attachments).length },
  { key: 'starred', label: 'Starred', icon: 'star', iconColor: 'text-amber-500', count: visible.value.filter(m => m.starred).length }
])

const filtered = computed(() => {
  if (activeFilter.value === 'snoozed') return [...snoozedMessages.value]
  let list = [...visible.value]
  if (activeFilter.value === 'unread') list = list.filter(m => m.unread)
  else if (activeFilter.value === 'starred' || activeFilter.value === 'vip') list = list.filter(m => m.starred)
  else if (activeFilter.value === 'attach') list = list.filter(m => m.has_attachments)
  return list
})

// Threading disabled: subject-based grouping merged unrelated conversations
// (e.g. two different "Hello" subjects). Show flat list until server
// provides real thread IDs. Keep `threads` shape so template stays stable.
const expandedThread = ref(null)

const threads = computed(() => {
  return filtered.value.map((m) => ({
    key: String(m.id),
    messages: [m],
    latest: m,
    count: 1,
    unread: m.unread ? 1 : 0,
    senders: [m.senderName || '?'],
  }))
})

function toggleThread(key) {
  expandedThread.value = expandedThread.value === key ? null : key
}

const folderName = computed(() => String(route.query.folder || 'INBOX'))

const emptyTitle = computed(() => {
  if (query.value.trim()) return 'No messages match your search.'
  if (activeFilter.value === 'snoozed') return 'Nothing snoozed.'
  if (activeFilter.value === 'unread') return 'No unread messages.'
  if (activeFilter.value === 'starred') return 'No starred messages.'
  if (activeFilter.value === 'attach') return 'No messages with attachments.'
  const f = folderName.value.toLowerCase()
  if (f === 'sent') return 'No sent mail yet.'
  if (f === 'drafts') return 'No drafts.'
  if (f === 'spam' || f === 'junk') return 'No spam. Nice.'
  if (f === 'trash' || f === 'deleted') return 'Trash is empty.'
  if (f === 'archive') return 'Nothing archived.'
  return "You're all caught up."
})

const emptySubtitle = computed(() => {
  if (query.value.trim()) return 'Try a different sender, subject, or keyword.'
  if (activeFilter.value === 'snoozed') return 'Snooze a message to see it here when it wakes up.'
  if (activeFilter.value !== 'all') return 'Messages matching this filter will appear here.'
  const f = folderName.value.toLowerCase()
  if (f === 'drafts') return 'Drafts you save on this device stay local.'
  if (f === 'sent') return 'Mail you send will appear here.'
  return 'New mail will appear here after sync.'
})

async function reload() {
  if (!accountsStore.accounts.length) return
  const limit = prefs.value.syncLimit || 50
  const q = query.value.trim()
  if (accountsStore.unified) {
    await mailStore.loadUnified(accountsStore.accounts, { query: q, limit, folderName: folderName.value })
  } else if (accountsStore.activeAccount) {
    await mailStore.loadMessages(accountsStore.activeAccount, { query: q, limit, folderName: folderName.value })
  }
}

function onSearch() {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(reload, 400)
}

function setFilter(key) { activeFilter.value = key }

function unsnooze(id) {
  unsnoozeMessage(id)
  notice.value = 'Message unsnoozed'
  setTimeout(() => { notice.value = '' }, 2000)
}

function pickAccount(id) {
  tap()
  accountsStore.setActive(id)
  showSwitcher.value = false
  mailStore.clear()
  reload()
}

function openMessage(id) {
  mailStore.markRead(id)
  router.push(`/message/${id}`)
}

async function handleArchive(id) {
  try {
    await mailStore.archiveMessage(id)
    notice.value = 'Message archived'
    setTimeout(() => { notice.value = '' }, 2000)
  } catch (e) {
    notice.value = 'Failed to archive message'
    setTimeout(() => { notice.value = '' }, 2000)
  }
}

async function alertNewMail(newOnes) {
  if (!newOnes.length) return
  const first = newOnes[0]
  const title = newOnes.length === 1 ? (first.senderName || 'New mail') : `${newOnes.length} new messages`
  const body = newOnes.length === 1 ? (first.subject || '') : (first.subject || '')
  // Native local notification when available…
  try {
    const { LocalNotifications } = await import('@capacitor/local-notifications')
    const perm = await LocalNotifications.checkPermissions()
    if (perm.display !== 'granted') await LocalNotifications.requestPermissions()
    await LocalNotifications.schedule({
      notifications: [{ title, body, id: Date.now() % 2147483647, schedule: { at: new Date(Date.now() + 500) } }],
    })
    return
  } catch { /* not native — fall through to in-app notice */ }
  // …otherwise the Web Notification API, else an in-app banner.
  try {
    if ('Notification' in window && Notification.permission === 'granted') {
      new Notification(title, { body })
      return
    }
    if ('Notification' in window && Notification.permission === 'default') {
      await Notification.requestPermission()
      if (Notification.permission === 'granted') {
        new Notification(title, { body })
        return
      }
    }
  } catch { /* ignore */ }
  notice.value = newOnes.length === 1 ? `New mail: ${first.subject || '(no subject)'}` : `${newOnes.length} new messages`
  setTimeout(() => { notice.value = '' }, 6000)
}

async function refresh() {
  syncing.value = true
  try {
    const target = accountsStore.unified ? accountsStore.accounts : (accountsStore.activeAccount ? [accountsStore.activeAccount] : [])
    const before = new Set(mailStore.messages.map(m => String(m.id)))
    for (const a of target) {
      await mailStore.sync(a)
    }
    await reload()
    const fresh = mailStore.messages.filter(m => !before.has(String(m.id)) && m.unread && !isBlocked(m.from))
    if (prefs.value.notifyNew && fresh.length) {
      alertNewMail(fresh)
    }
    if (pullRefreshing.value) successHaptic()
  } catch {
    if (pullRefreshing.value) errorHaptic()
    notice.value = 'Sync failed — check connection and try again'
    setTimeout(() => { notice.value = '' }, 4000)
  } finally {
    syncing.value = false
    stampSync()
  }
}

function setupAutoSync() {
  if (autoTimer) { clearInterval(autoTimer); autoTimer = null }
  const sec = prefs.value.autoSyncSec || 0
  if (sec > 0) {
    autoTimer = setInterval(() => { if (!syncing.value) refresh() }, sec * 1000)
  }
}

// Pull to refresh handlers
function onTouchStart(e) {
  if (window.scrollY > 0 || syncing.value || pullRefreshing.value) return
  pullStartY = e.touches[0].clientY
  pullStarted = true
}

function onTouchMove(e) {
  if (!pullStarted) return
  const currentY = e.touches[0].clientY
  const diff = currentY - pullStartY
  if (diff > 0 && window.scrollY === 0) {
    pullDistance.value = Math.min(diff, 150)
    if (diff > 10) {
      e.preventDefault()
    }
  }
}

function onTouchEnd() {
  if (!pullStarted) return
  pullStarted = false
  if (pullDistance.value > 80 && !pullRefreshing.value) {
    pullRefreshing.value = true
    refresh().finally(() => {
      pullRefreshing.value = false
      pullDistance.value = 0
    })
  } else {
    pullDistance.value = 0
  }
}

watch(() => accountsStore.activeId, () => { mailStore.clear(); reload() })
watch(() => route.query.folder, () => { mailStore.clear(); reload() })
watch(() => route.query.focus, (f) => {
  if (f === 'search') {
    query.value = ''
    reload()
    requestAnimationFrame(() => searchInput.value?.focus?.())
  }
})
watch(() => prefs.value.autoSyncSec, setupAutoSync)

onMounted(async () => {
  await accountsStore.loadAccounts()
  pruneSnoozed()
  // Instant paint from cache, then network refresh replaces it.
  const scope = accountsStore.unified ? 'unified' : (accountsStore.activeAccount ? `acct:${accountsStore.activeAccount.id}` : null)
  if (scope && !query.value.trim()) {
    if (mailStore.restoreCache(scope, folderName.value)) {
      syncText.value = 'Showing cached mail · syncing…'
    }
  }
  await reload()
  stampSync()
  setupAutoSync()
  if (route.query.focus === 'search') {
    requestAnimationFrame(() => searchInput.value?.focus?.())
  }
})

onUnmounted(() => {
  if (autoTimer) clearInterval(autoTimer)
})
</script>
