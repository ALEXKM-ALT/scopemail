import { ref, watch } from 'vue'

const LS_KEY = 'scopemail_prefs_v1'

const defaults = {
  signatures: {},        // {accountId: text}
  blocked: [],           // [lowercased addresses]
  fontSize: 'm',         // s | m | l
  density: 'comfortable',// comfortable | compact
  theme: 'light',        // light | dark
  syncLimit: 50,         // messages per sync
  autoSyncSec: 0,        // 0 = off, else interval
  notifyNew: false,      // new-mail alerts
  lastSeenIds: {},       // {accountId: newest message id seen}
  blockRemote: true,     // block remote images/trackers until user taps "Load images"
  snoozed: {},           // {messageId: ISO timestamp to wake at}
  templates: [],         // [{id, name, subject, body}]
}

function load() {
  try {
    return { ...defaults, ...JSON.parse(localStorage.getItem(LS_KEY) || '{}') }
  } catch {
    return { ...defaults }
  }
}

const state = ref(load())

watch(state, (v) => {
  try { localStorage.setItem(LS_KEY, JSON.stringify(v)) } catch { /* ignore */ }
}, { deep: true })

function applyDisplay() {
  const root = document.documentElement
  root.dataset.fontSize = state.value.fontSize
  root.dataset.density = state.value.density
  root.classList.toggle('dark', state.value.theme === 'dark')
}

applyDisplay()
watch(() => [state.value.fontSize, state.value.density, state.value.theme], applyDisplay)

export function usePrefs() {
  function signatureFor(accountId) {
    return (state.value.signatures[String(accountId)] || '').trim()
  }

  function setSignature(accountId, text) {
    const next = { ...state.value.signatures }
    if ((text || '').trim()) next[String(accountId)] = text
    else delete next[String(accountId)]
    state.value.signatures = next
  }

  function isBlocked(address) {
    const a = String(address || '').toLowerCase().trim()
    return !!a && state.value.blocked.includes(a)
  }

  function blockSender(address) {
    const a = String(address || '').toLowerCase().trim()
    if (a && !state.value.blocked.includes(a)) {
      state.value.blocked = [...state.value.blocked, a]
    }
  }

  function unblockSender(address) {
    const a = String(address || '').toLowerCase().trim()
    state.value.blocked = state.value.blocked.filter(b => b !== a)
  }

  function markSeen(accountId, messageId) {
    if (!messageId) return
    state.value.lastSeenIds = { ...state.value.lastSeenIds, [String(accountId)]: String(messageId) }
  }

  function pruneSnoozed() {
    const now = Date.now()
    let changed = false
    const next = { ...state.value.snoozed }
    for (const [id, until] of Object.entries(next)) {
      if (new Date(until).getTime() <= now) {
        delete next[id]
        changed = true
      }
    }
    if (changed) state.value.snoozed = next
  }

  function snoozeMessage(messageId, untilIso) {
    if (!messageId || !untilIso) return
    state.value.snoozed = { ...state.value.snoozed, [String(messageId)]: untilIso }
  }

  function unsnoozeMessage(messageId) {
    const next = { ...state.value.snoozed }
    if (String(messageId) in next) {
      delete next[String(messageId)]
      state.value.snoozed = next
    }
  }

  function isSnoozed(messageId) {
    const until = state.value.snoozed[String(messageId)]
    if (!until) return false
    if (new Date(until).getTime() <= Date.now()) {
      unsnoozeMessage(messageId)
      return false
    }
    return true
  }

  function snoozedList() {
    pruneSnoozed()
    return Object.entries(state.value.snoozed)
      .map(([id, until]) => ({ id, until }))
      .sort((a, b) => new Date(a.until) - new Date(b.until))
  }

  function addTemplate(name, subject, body) {
    const t = { id: String(Date.now()), name: (name || '').trim() || 'Untitled', subject: subject || '', body: body || '' }
    state.value.templates = [...state.value.templates, t]
    return t
  }

  function deleteTemplate(id) {
    state.value.templates = state.value.templates.filter(t => String(t.id) !== String(id))
  }

  return { prefs: state, signatureFor, setSignature, isBlocked, blockSender, unblockSender, markSeen, snoozeMessage, unsnoozeMessage, isSnoozed, snoozedList, pruneSnoozed, addTemplate, deleteTemplate }
}
