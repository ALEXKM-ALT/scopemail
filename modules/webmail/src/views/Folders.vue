<template>
  <div class="px-4 sm:px-6 py-4 pb-24 max-w-[860px] mx-auto">
    <div class="lg:hidden mb-4">
      <h1 class="text-[18px] leading-6 font-semibold text-on-surface">Folders</h1>
      <p class="text-body-sm text-muted mt-0.5">Browse your mailbox folders.</p>
    </div>

    <div v-if="loading" class="flex items-center justify-center py-12 text-muted gap-2">
      <MIcon name="sync" :size="18" class="animate-spin"/>
      <span class="text-body-md">Loading folders…</span>
    </div>
    <div v-else-if="!folders.length" class="flex flex-col items-center justify-center py-16 text-center">
      <MIcon name="folder" :size="40" class="text-muted/40 mb-3"/>
      <span class="text-headline-sm text-on-surface">No folders</span>
      <span class="text-body-sm text-muted mt-1">Folders will appear once your mailbox is available.</span>
    </div>
    <div v-else class="rounded-lg border border-divider bg-surface-container-lowest overflow-hidden divide-y divide-divider">
      <button v-for="f in folders" :key="f.name" class="w-full h-14 flex items-center gap-3 px-3.5 hover:bg-surface-1 transition-colors text-left" type="button" @click="openFolder(f.name)">
        <div class="w-8 h-8 rounded-md bg-surface-container flex items-center justify-center shrink-0">
          <MIcon :name="folderIcon(f.name)" :size="17" class="text-muted" />
        </div>
        <div class="flex-1 text-left min-w-0">
          <span class="text-label-lg text-on-surface block truncate">{{ f.name }}</span>
        </div>
        <MIcon name="chevron_right" :size="16" class="text-muted" />
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import MIcon from '@/components/MIcon.vue'
import { useAccountsStore } from '@/store/accounts'
import { gatewayApi } from '@/api/gatewayApi'

const router = useRouter()
const accountsStore = useAccountsStore()
const folders = ref([])
const loading = ref(false)

const ICONS = { inbox: 'inbox', sent: 'send', drafts: 'edit_note', draft: 'edit_note', spam: 'report', junk: 'report', trash: 'delete', deleted: 'delete', archive: 'archive', starred: 'star' }

function folderIcon(name) {
  return ICONS[String(name || '').toLowerCase()] || 'folder'
}

function openFolder(name) {
  router.push({ path: '/', query: { folder: name } })
}

onMounted(async () => {
  await accountsStore.loadAccounts()
  const acc = accountsStore.activeAccount || accountsStore.accounts[0]
  if (!acc) return
  loading.value = true
  try {
    const res = await gatewayApi.folders(acc.id)
    folders.value = res.data || []
  } catch {
    folders.value = []
  } finally {
    loading.value = false
  }
})
</script>
