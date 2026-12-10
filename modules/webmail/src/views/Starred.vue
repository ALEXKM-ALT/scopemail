<template>
  <div class="px-4 sm:px-6 flex flex-col gap-2 pb-24 py-4 max-w-[1280px] w-full mx-auto">
    <div class="lg:hidden mb-2">
      <h1 class="text-[18px] leading-6 font-semibold text-on-surface">Starred</h1>
      <p class="text-body-sm text-muted mt-0.5">{{ starred.length }} saved message{{ starred.length === 1 ? '' : 's' }}.</p>
    </div>
    <div v-if="loading" class="flex items-center justify-center py-12 text-muted gap-2">
      <MIcon name="sync" :size="18" class="animate-spin"/>
      <span class="text-body-md">Loading starred…</span>
    </div>
    <div v-else-if="starred.length === 0" class="flex flex-col items-center justify-center py-16 text-center">
      <MIcon name="star" :size="40" class="text-muted/40 mb-3"/>
      <span class="text-headline-sm text-on-surface">No starred messages</span>
      <span class="text-body-sm text-muted mt-1">Star important emails for quick access.</span>
    </div>
    <MessageCard
      v-for="m in starred"
      :key="m.id"
      :m="m"
      @open="openMessage"
      @star="mailStore.toggleStar"
    />
  </div>
</template>

<script setup>
import MIcon from '@/components/MIcon.vue'
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import MessageCard from '@/components/MessageCard.vue'
import { useAccountsStore } from '@/store/accounts'
import { useMailStore } from '@/store/mail'

const router = useRouter()
const accountsStore = useAccountsStore()
const mailStore = useMailStore()
const loading = ref(false)

const starred = computed(() => mailStore.messages.filter(m => m.starred))

function openMessage(id) {
  mailStore.markRead(id)
  router.push(`/message/${id}`)
}

onMounted(async () => {
  await accountsStore.loadAccounts()
  if (!accountsStore.accounts.length) return
  loading.value = true
  if (accountsStore.unified) {
    await mailStore.loadUnified(accountsStore.accounts)
  } else if (accountsStore.activeAccount) {
    await mailStore.loadMessages(accountsStore.activeAccount)
  }
  loading.value = false
})
</script>
