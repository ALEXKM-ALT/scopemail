import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { gatewayApi } from '@/api/gatewayApi'

export const useAccountsStore = defineStore('accounts', () => {
  const accounts = ref([])
  const providers = ref([])
  const loaded = ref(false)
  const loading = ref(false)
  const error = ref('')

  const activeId = ref(localStorage.getItem('activeAccountId') || 'all')
  const unified = computed(() => activeId.value === 'all')

  const activeAccount = computed(() =>
    accounts.value.find(a => String(a.id) === String(activeId.value)) || null
  )

  function setActive(id) {
    activeId.value = id
    localStorage.setItem('activeAccountId', id)
  }

  async function loadProviders() {
    try {
      const res = await gatewayApi.providers()
      providers.value = res.data || []
    } catch (e) {
      providers.value = []
    }
  }

  async function loadAccounts() {
    loading.value = true
    error.value = ''
    try {
      const res = await gatewayApi.accounts()
      accounts.value = res.data || []
      loaded.value = true
      if (activeId.value !== 'all' && !accounts.value.some(a => String(a.id) === String(activeId.value))) {
        setActive('all')
      }
    } catch (e) {
      error.value = e.response?.data?.detail || e.response?.data?.error || 'Failed to load accounts'
    } finally {
      loading.value = false
    }
    return accounts.value
  }

  async function addAccount(payload) {
    try {
      const res = await gatewayApi.addAccount(payload)
      await loadAccounts()
      setActive(String(res.data.id))
      return { success: true, account: res.data }
    } catch (e) {
      const d = e.response?.data || {}
      return { success: false, error: d.detail || d.error || 'Could not add account' }
    }
  }

  async function removeAccount(id) {
    try {
      await gatewayApi.removeAccount(id)
      await loadAccounts()
      return { success: true }
    } catch (e) {
      return { success: false, error: 'Could not remove account' }
    }
  }

  async function testAccount(id) {
    try {
      const res = await gatewayApi.testAccount(id)
      return { success: true, data: res.data }
    } catch (e) {
      const d = e.response?.data || {}
      return { success: false, error: d.detail || d.error || 'Connection failed' }
    }
  }

  async function updateAccount(id, payload) {
    try {
      const res = await gatewayApi.updateAccount(id, payload)
      await loadAccounts()
      return { success: true, account: res.data }
    } catch (e) {
      const d = e.response?.data || {}
      return { success: false, error: d.detail || d.error || 'Could not update account' }
    }
  }

  return {
    accounts, providers, loaded, loading, error,
    activeId, unified, activeAccount,
    setActive, loadProviders, loadAccounts, addAccount, removeAccount, testAccount, updateAccount
  }
})
