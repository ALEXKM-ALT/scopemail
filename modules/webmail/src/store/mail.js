import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { gatewayApi } from '@/api/gatewayApi'

function initialsOf(name, address) {
  const base = (name || address || '?').trim()
  if (!base || base === '?') return '?'
  const parts = base.split(/\s+/)
  if (parts.length >= 2) return (parts[0][0] + parts[1][0]).toUpperCase()
  return base.slice(0, 2).toUpperCase()
}

function formatTime(iso) {
  if (!iso) return ''
  const d = new Date(iso)
  if (isNaN(d.getTime())) return ''
  const now = new Date()
  const sameDay = d.toDateString() === now.toDateString()
  const yest = new Date(now)
  yest.setDate(now.getDate() - 1)
  if (sameDay) {
    let h = d.getHours()
    const m = String(d.getMinutes()).padStart(2, '0')
    const ap = h >= 12 ? 'PM' : 'AM'
    h = h % 12 || 12
    return `${h}:${m} ${ap}`
  }
  if (d.toDateString() === yest.toDateString()) return 'Yesterday'
  return d.toLocaleDateString(undefined, { month: 'short', day: 'numeric' })
}

function formatSize(bytes) {
  if (!bytes) return ''
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(0)} KB`
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`
}

export function toCard(m, account) {
  const senderName = m.from_name || m.from_address || '(unknown)'
  return {
    ...m,
    accountId: account?.id,
    accountEmail: account?.email || '',
    accountLabel: account?.label || account?.email || '',
    senderInitials: initialsOf(m.from_name, m.from_address),
    senderName,
    senderRole: account?.label && account.label !== account?.email ? account.label : '',
    from: m.from_address || '',
    time: formatTime(m.date),
    unread: !m.seen,
    starred: !!m.flagged,
    priority: 'normal',
    spfPass: false,
    dkimPass: false,
    category: 'normal',
    // List API has no filenames — don't fake one. UI shows generic badge.
    attachment: m.has_attachments
      ? { name: '', size: formatSize(m.size), type: 'file', generic: true }
      : null
  }
}

export const useMailStore = defineStore('mail', () => {
  const messages = ref([])
  const loading = ref(false)
  const error = ref('')
  const folder = ref('INBOX')
  const detail = ref(null)
  const detailLoading = ref(false)
  const servedFromCache = ref(false)

  const unreadCount = computed(() => messages.value.filter(m => m.unread).length)

  function messageById(id) {
    return messages.value.find(m => String(m.id) === String(id)) || null
  }

  // ── Instant-inbox cache (stale-while-revalidate) ──────────────
  // Stores the last list snapshot per scope+folder in localStorage so the
  // inbox paints instantly on open, then the network refresh replaces it.
  // Bodies are stripped and the list capped — small, quota-safe payloads.
  const CACHE_PREFIX = 'scopemail_inbox_cache_v1:'
  const CACHE_MAX = 50

  function cacheKey(scope, folderName) {
    return `${CACHE_PREFIX}${scope}:${String(folderName || 'INBOX').toUpperCase()}`
  }

  function slimCard(m) {
    const { body, ...rest } = m
    return rest
  }

  function saveCache(scope, folderName, list) {
    try {
      localStorage.setItem(
        cacheKey(scope, folderName),
        JSON.stringify({ ts: Date.now(), messages: (list || []).slice(0, CACHE_MAX).map(slimCard) }),
      )
    } catch { /* quota or private mode — cache is best-effort */ }
  }

  function restoreCache(scope, folderName) {
    try {
      const raw = localStorage.getItem(cacheKey(scope, folderName))
      if (!raw) return false
      const snap = JSON.parse(raw)
      if (!snap || !Array.isArray(snap.messages) || !snap.messages.length) return false
      messages.value = snap.messages
      folder.value = folderName
      servedFromCache.value = true
      return true
    } catch {
      return false
    }
  }

  async function loadMessages(account, { folderName = 'INBOX', query = '', limit = 50 } = {}) {
    folder.value = folderName
    servedFromCache.value = false
    loading.value = true
    error.value = ''
    try {
      const res = await gatewayApi.messages(account.id, { folder: folderName, limit, q: query })
      messages.value = (res.data || []).map(m => toCard(m, account))
      if (!query) saveCache(`acct:${account.id}`, folderName, messages.value)
    } catch (e) {
      const d = e.response?.data || {}
      error.value = d.detail || d.error || 'Failed to load messages'
      messages.value = []
    } finally {
      loading.value = false
    }
  }

  async function loadUnified(accountsList, { folderName = 'INBOX', query = '', limit = 25 } = {}) {
    folder.value = folderName
    servedFromCache.value = false
    loading.value = true
    error.value = ''
    const all = []
    for (const account of accountsList) {
      try {
        const res = await gatewayApi.messages(account.id, { folder: folderName, limit, q: query })
        for (const m of res.data || []) all.push(toCard(m, account))
      } catch (e) {
        // one failing account must not break the unified inbox
      }
    }
    all.sort((a, b) => new Date(b.date || 0) - new Date(a.date || 0))
    messages.value = all
    if (!query) saveCache('unified', folderName, all)
    loading.value = false
  }

  async function loadDetail(id) {
    detailLoading.value = true
    detail.value = null
    try {
      const res = await gatewayApi.messageDetail(id)
      const m = res.data
      const local = messageById(id)
      detail.value = {
        ...toCard(m, local ? { id: local.accountId, email: local.accountEmail, label: local.accountLabel } : null),
        body: m.html || (m.text ? `<pre style="white-space:pre-wrap;font-family:inherit">${m.text}</pre>` : ''),
        to: m.to || '',
        cc: m.cc || '',
        dateFull: m.date ? new Date(m.date).toLocaleString() : '',
        attachments: (m.attachments || []).map(a => ({
          name: a.filename || 'attachment',
          size: formatSize(a.size),
          type: (a.filename || '').toLowerCase().endsWith('.pdf') ? 'pdf' : 'file'
        }))
      }
      if (local) {
        local.unread = false
        local.seen = true
      }
      return detail.value
    } finally {
      detailLoading.value = false
    }
  }

  function removeMessageLocal(id) {
    messages.value = messages.value.filter(m => String(m.id) !== String(id))
    if (detail.value && String(detail.value.id) === String(id)) detail.value = null
  }

  async function deleteMessage(id) {
    await gatewayApi.deleteMessage(id)
    removeMessageLocal(id)
    return true
  }

  async function archiveMessage(id, folder = 'Archive') {
    await gatewayApi.archiveMessage(id, folder)
    removeMessageLocal(id)
    return true
  }

  async function toggleStar(id) {    const m = messageById(id) || detail.value
    if (!m) return
    const next = !m.starred
    m.starred = next
    m.flagged = next
    try {
      await gatewayApi.markStarred(id, next)
    } catch (e) {
      m.starred = !next
      m.flagged = !next
    }
  }

  async function markRead(id) {
    const m = messageById(id)
    if (!m || !m.unread) return
    m.unread = false
    m.seen = true
    if (detail.value && String(detail.value.id) === String(id)) {
      detail.value.unread = false
      detail.value.seen = true
    }
    try {
      await gatewayApi.markRead(id, true)
    } catch (e) {
      // keep local state; server syncs on next load
    }
  }

  async function setRead(id, read) {
    const m = messageById(id) || (detail.value && String(detail.value.id) === String(id) ? detail.value : null)
    const unread = !read
    if (m) {
      m.unread = unread
      m.seen = read
    }
    if (detail.value && String(detail.value.id) === String(id)) {
      detail.value.unread = unread
      detail.value.seen = read
    }
    try {
      await gatewayApi.markRead(id, read)
    } catch (e) {
      // keep local state; server syncs on next load
    }
  }

  async function sync(account) {
    try {
      const res = await gatewayApi.syncAccount(account.id, folder.value)
      return res.data
    } catch (e) {
      return null
    }
  }

  async function send(accountId, payload) {
    const res = await gatewayApi.send(accountId, payload)
    return res.data
  }

  function clear() {
    messages.value = []
    detail.value = null
    error.value = ''
  }

  return {
    messages, loading, error, folder, detail, detailLoading, unreadCount, servedFromCache,
    messageById, loadMessages, loadUnified, loadDetail, restoreCache,
    toggleStar, markRead, setRead, sync, send, clear,
    removeMessageLocal, deleteMessage, archiveMessage
  }
})
