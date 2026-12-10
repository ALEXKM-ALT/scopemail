<template>
  <div class="flex min-h-screen min-h-[100dvh] bg-surface text-on-surface">
    <aside v-if="showNav" class="hidden lg:flex lg:flex-col lg:w-sidebar lg:bg-surface-container-lowest lg:border-r lg:border-divider lg:fixed lg:inset-y-0 lg:left-0 lg:z-40">
      <div class="h-12 px-4 flex items-center gap-2.5 border-b border-divider shrink-0">
        <img :src="asset('logo.svg')" alt="" class="h-7 w-7 rounded-md" />
        <span class="text-brand text-[16px] leading-5 tracking-tight"><span class="font-bold">Scope</span><span class="font-medium text-primary">Mail</span></span>
      </div>

      <div class="px-3 py-3">
        <button
          class="w-full h-9 flex items-center justify-center gap-2 rounded-lg bg-primary px-3 text-white text-label-lg font-semibold hover:bg-primary-hover active:scale-[0.99] transition-colors"
          type="button"
          @click="router.push('/compose')"
        >
          <MIcon name="edit" :size="18" />
          <span>Compose</span>
        </button>
      </div>

      <nav class="flex-1 overflow-y-auto px-2 pb-4">
        <button
          v-for="item in drawerMain"
          :key="item.key"
          class="w-full h-8 flex items-center gap-2.5 px-2.5 rounded-lg text-left transition-colors"
          :class="drawerActive(item) ? 'bg-primary-tint text-primary font-semibold' : 'text-on-surface-variant hover:bg-surface-1'"
          type="button"
          @click="goDrawer(item)"
        >
          <MIcon :name="item.icon" :size="18" />
          <span class="flex-1 text-label-lg">{{ item.label }}</span>
          <span v-if="item.count != null" class="font-mono text-[11px] text-muted">{{ item.count }}</span>
        </button>

        <p class="px-2.5 pt-4 pb-1 text-[11px] leading-4 font-semibold uppercase tracking-[0.08em] text-muted">Folders</p>
        <button
          v-for="f in drawerFolders"
          :key="f"
          class="w-full h-8 flex items-center gap-2.5 px-2.5 rounded-lg text-left transition-colors"
          :class="isFolder(f) ? 'bg-primary-tint text-primary font-semibold' : 'text-on-surface-variant hover:bg-surface-1'"
          type="button"
          @click="goFolder(f)"
        >
          <MIcon name="folder" :size="18" />
          <span class="flex-1 text-label-lg">{{ f }}</span>
        </button>

        <div class="border-t border-divider mt-3 pt-2">
          <button class="w-full h-8 flex items-center gap-2.5 px-2.5 rounded-lg text-left text-on-surface-variant hover:bg-surface-1" type="button" @click="goDrawer({ path: '/accounts' })">
            <MIcon name="manage_accounts" :size="18" />
            <span class="flex-1 text-label-lg">Accounts</span>
          </button>
          <button class="w-full h-8 flex items-center gap-2.5 px-2.5 rounded-lg text-left text-on-surface-variant hover:bg-surface-1" type="button" @click="goDrawer({ path: '/settings' })">
            <MIcon name="settings" :size="18" />
            <span class="flex-1 text-label-lg">Settings</span>
          </button>
        </div>
      </nav>

      <div class="px-3 py-3 border-t border-divider">
        <div class="flex items-center gap-2.5">
          <div class="w-8 h-8 rounded-full bg-primary flex items-center justify-center text-on-primary text-[12px] font-semibold shrink-0">
            {{ avatarLetter }}
          </div>
          <div class="min-w-0 flex-1">
            <p class="text-label-md text-on-surface truncate">{{ displayName }}</p>
            <p class="text-[11px] leading-4 text-muted truncate">{{ authStore.email }}</p>
          </div>
        </div>
      </div>
    </aside>

    <div class="flex-1 lg:ml-sidebar">
      <header
        v-if="showHeader"
        class="lg:hidden fixed top-0 inset-x-0 z-50 bg-surface-container-lowest border-b border-divider pt-safe"
      >
        <div class="h-12 px-3 flex items-center justify-between gap-2">
          <div class="flex items-center gap-2 min-w-0">
            <button
              v-if="showNav"
              aria-label="Open menu"
              class="w-11 h-11 -ml-2 flex items-center justify-center rounded-lg text-on-surface-variant hover:text-on-surface hover:bg-surface-container transition-colors"
              type="button"
              @click="drawer = true"
            >
              <MIcon name="menu" :size="22" />
            </button>
            <span class="text-brand text-[16px] leading-5 font-bold tracking-tight truncate">ScopeMail</span>
          </div>
          <div class="flex items-center gap-0.5 shrink-0">
            <button
              v-if="title !== 'Starred' && title !== 'Folders' && title !== 'Settings'"
              aria-label="Compose new message"
              class="w-11 h-11 flex items-center justify-center rounded-lg text-on-surface-variant hover:text-on-surface hover:bg-surface-container transition-colors"
              @click="router.push('/compose')"
            >
              <MIcon name="edit" :size="20" />
            </button>
            <button
              aria-label="Accounts"
              class="w-8 h-8 rounded-full bg-primary flex items-center justify-center text-on-primary text-[12px] font-semibold"
              type="button"
              @click="router.push('/accounts')"
            >
              {{ avatarLetter }}
            </button>
          </div>
        </div>
      </header>

      <header v-if="showHeader" class="hidden lg:block sticky top-0 z-40 bg-surface-container-lowest border-b border-divider">
        <div class="h-12 px-6 flex items-center justify-between gap-4">
          <span class="text-headline-md text-on-surface truncate">{{ title }}</span>
          <button
            v-if="title !== 'Starred' && title !== 'Folders' && title !== 'Settings'"
            aria-label="Compose new message"
            class="h-9 flex items-center gap-2 rounded-lg bg-primary px-3.5 text-white text-label-lg font-semibold hover:bg-primary-hover transition-colors"
            @click="router.push('/compose')"
          >
            <MIcon name="edit" :size="18" />
            <span>Compose</span>
          </button>
        </div>
      </header>

      <main class="w-full bg-surface" :class="showHeader ? 'pt-12' : 'pt-0'" style="min-height:100dvh">
        <router-view />
      </main>
    </div>

    <div v-if="drawer" class="lg:hidden fixed inset-0 z-[60]" role="dialog" aria-modal="true" aria-label="Menu">
      <div class="absolute inset-0 bg-inverse-surface/50 fade-in" @click="drawer = false"></div>
      <aside class="absolute left-0 top-0 bottom-0 w-[300px] max-w-[85vw] bg-surface-container-lowest border-r border-divider shadow-xl flex flex-col slide-in-left">
        <div class="h-12 px-4 flex items-center border-b border-divider shrink-0">
          <span class="text-brand text-[17px] leading-6 tracking-tight"><span class="font-bold">Scope</span><span class="font-medium text-primary">Mail</span></span>
        </div>
        <div class="px-3 py-3 border-b border-divider">
          <div class="flex items-center gap-2.5">
            <div class="w-8 h-8 rounded-full bg-primary flex items-center justify-center text-on-primary text-[12px] font-semibold">
              {{ avatarLetter }}
            </div>
            <div class="min-w-0 flex-1">
              <p class="text-label-md text-on-surface truncate">{{ displayName }}</p>
              <p class="text-[11px] leading-4 text-muted truncate">{{ authStore.email }}</p>
            </div>
          </div>
        </div>
        <nav class="flex-1 overflow-y-auto px-2 py-3">
          <button
            v-for="item in drawerMain"
            :key="item.key"
            class="w-full h-11 flex items-center gap-3 px-3 rounded-lg text-left transition-colors"
            :class="drawerActive(item) ? 'bg-primary-tint text-primary font-semibold' : 'text-on-surface-variant hover:bg-surface-1'"
            type="button"
            @click="goDrawer(item)"
          >
            <MIcon :name="item.icon" :size="20" />
            <span class="flex-1 text-label-lg">{{ item.label }}</span>
            <span v-if="item.count != null" class="font-mono text-[11px] text-muted">{{ item.count }}</span>
          </button>

          <p class="px-3 pt-4 pb-1 text-[11px] leading-4 font-semibold uppercase tracking-[0.08em] text-muted">Folders</p>
          <button
            v-for="f in drawerFolders"
            :key="f"
            class="w-full h-11 flex items-center gap-3 px-3 rounded-lg text-left transition-colors"
            :class="isFolder(f) ? 'bg-primary-tint text-primary font-semibold' : 'text-on-surface-variant hover:bg-surface-1'"
            type="button"
            @click="goFolder(f)"
          >
            <MIcon name="folder" :size="20" />
            <span class="flex-1 text-label-lg">{{ f }}</span>
          </button>

          <div class="border-t border-divider mt-3 pt-2">
            <button class="w-full h-11 flex items-center gap-3 px-3 rounded-lg text-left text-on-surface-variant hover:bg-surface-1" type="button" @click="goDrawer({ path: '/accounts' })">
              <MIcon name="manage_accounts" :size="20" />
              <span class="flex-1 text-label-lg">Accounts</span>
            </button>
            <button class="w-full h-11 flex items-center gap-3 px-3 rounded-lg text-left text-on-surface-variant hover:bg-surface-1" type="button" @click="goDrawer({ path: '/settings' })">
              <MIcon name="settings" :size="20" />
              <span class="flex-1 text-label-lg">Settings</span>
            </button>
          </div>
        </nav>
        <p class="px-4 py-3 border-t border-divider text-[11px] leading-4 text-muted">ScopeMail — secure mail infrastructure</p>
      </aside>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import MIcon from '@/components/MIcon.vue'
import { useAuthStore } from '@/store/auth'
import { useMailStore } from '@/store/mail'
import { useAccountsStore } from '@/store/accounts'
import { asset } from '@/utils/assets'
import { onMounted } from 'vue'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const mailStore = useMailStore()
const accountsStore = useAccountsStore()

const drawer = ref(false)

const displayName = computed(() =>
  ((authStore.user?.first_name || '') + ' ' + (authStore.user?.last_name || '')).trim() || 'ScopeMail User'
)

const avatarLetter = computed(() =>
  (displayName.value?.[0] || authStore.email?.[0] || 'S').toUpperCase()
)

onMounted(async () => {
  if (authStore.isAuthenticated && !authStore.user) {
    authStore.fetchProfile().catch(() => {})
  }
  try {
    await accountsStore.loadAccounts()
    const acc = accountsStore.activeAccount || accountsStore.accounts[0]
    if (acc) {
      const { default: api } = await import('@/api/client')
      const res = await api.get(`/mail-gateway/accounts/${acc.id}/folders`)
      serverFolders.value = res.data || []
    }
  } catch { /* folders stay at Archive default */ }
})

const drawerMain = computed(() => [
  { key: 'inbox', label: 'Inbox', icon: 'inbox', path: '/', count: mailStore.unreadCount || null },
  { key: 'starred', label: 'Starred', icon: 'star', path: '/starred' },
  { key: 'sent', label: 'Sent', icon: 'send', folder: 'Sent' },
  { key: 'drafts', label: 'Drafts', icon: 'edit_note', folder: 'Drafts' },
  { key: 'spam', label: 'Spam', icon: 'report', folder: 'Junk' },
  { key: 'trash', label: 'Trash', icon: 'delete', folder: 'Trash' },
])
const MAIN_FOLDERS = new Set(['inbox', 'starred', 'sent', 'drafts', 'spam', 'junk', 'trash', 'archive'])
const serverFolders = ref([])
const drawerFolders = computed(() => {
  const extra = serverFolders.value
    .map(f => (typeof f === 'string' ? f : f.name))
    .filter(Boolean)
    .filter(n => !MAIN_FOLDERS.has(String(n).toLowerCase()))
  return ['Archive', ...extra]
})

const currentFolder = computed(() => String(route.query.folder || 'INBOX').toLowerCase())

function drawerActive(item) {
  if (item.path) return route.path === item.path && !route.query.folder
  if (item.folder) return route.path === '/' && currentFolder.value === item.folder.toLowerCase()
  return false
}
function isFolder(f) {
  return route.path === '/' && currentFolder.value === f.toLowerCase()
}
function goDrawer(item) {
  drawer.value = false
  if (item.folder) router.push({ path: '/', query: { folder: item.folder } })
  else router.push(item.path)
}
function goFolder(f) {
  drawer.value = false
  router.push({ path: '/', query: { folder: f } })
}

const titles = { inbox: 'Inbox', starred: 'Starred', folders: 'Folders', settings: 'Settings', message: 'Message', compose: 'Compose' }
const title = computed(() => titles[route.name] || 'ScopeMail')

const showHeader = computed(() => ['inbox', 'starred', 'folders', 'settings'].includes(route.name))
const showNav = computed(() => ['inbox', 'starred', 'folders', 'settings'].includes(route.name))
</script>
