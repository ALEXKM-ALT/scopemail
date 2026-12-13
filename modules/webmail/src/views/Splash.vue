<template>
  <div class="min-h-screen min-h-[100dvh] flex flex-col items-center justify-center bg-surface px-8">
    <img :src="asset('logo.svg')" alt="ScopeMail" class="w-20 h-20 rounded-2xl splash-pop" />
    <h1 class="mt-5 text-brand text-[30px] leading-none font-bold tracking-tight">ScopeMail</h1>
    <p class="mt-2 text-muted text-body-md">Your mail. Your space.</p>
    <div class="mt-10 w-40">
      <div class="h-1 rounded-full bg-surface-container overflow-hidden">
        <div class="h-full w-1/3 rounded-full bg-primary splash-bar"></div>
      </div>
      <p class="mt-4 text-center text-muted text-[11px] leading-4 font-medium">Fast. Secure. Reliable.</p>
    </div>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/store/auth'
import { asset } from '@/utils/assets'

const router = useRouter()
const authStore = useAuthStore()

onMounted(() => {
  setTimeout(() => {
    if (!localStorage.getItem('scopemail_onboarded')) {
      router.replace('/onboarding')
    } else if (authStore.isAuthenticated) {
      router.replace('/')
    } else {
      router.replace('/login')
    }
  }, 600)
})
</script>

<style scoped>
.splash-pop { animation: pop 0.6s cubic-bezier(0.34, 1.4, 0.4, 1) backwards; }
@keyframes pop {
  from { opacity: 0; transform: scale(0.7); }
  to { opacity: 1; transform: scale(1); }
}
.splash-bar { animation: slide 1.2s ease-in-out infinite; }
@keyframes slide {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(300%); }
}
</style>
