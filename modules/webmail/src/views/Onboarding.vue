<template>
  <div class="min-h-screen min-h-[100dvh] bg-surface flex flex-col px-6 pt-6 pb-8">
    <div class="w-full max-w-[440px] mx-auto flex flex-col flex-1">
      <div class="flex items-center justify-between">
        <span class="text-brand text-[18px] leading-6 font-bold tracking-tight">ScopeMail</span>
        <button class="h-8 px-2.5 rounded-md text-muted text-label-md hover:bg-surface-container transition-colors" type="button" @click="finish">Skip</button>
      </div>

      <div class="flex-1 flex flex-col items-center justify-center text-center">
        <div :key="step" class="fade-in flex flex-col items-center">
          <div class="w-20 h-20 rounded-xl flex items-center justify-center mb-6 bg-primary-tint text-primary">
            <MIcon :name="slides[step].icon" :size="36" />
          </div>
          <h1 class="text-[24px] leading-8 font-semibold text-on-surface whitespace-pre-line">{{ slides[step].title }}</h1>
          <p class="mt-2 text-body-md text-muted max-w-[300px]">{{ slides[step].text }}</p>
        </div>
      </div>

      <div class="flex items-center justify-center gap-1.5 mb-6">
        <span v-for="(_, i) in slides" :key="i" class="h-1.5 rounded-full transition-all"
          :class="i === step ? 'w-5 bg-primary' : 'w-1.5 bg-surface-container'"></span>
      </div>

      <button class="w-full h-10 rounded-lg bg-primary text-white text-label-lg font-semibold hover:bg-primary-hover transition-colors" type="button" @click="next">
        {{ step === slides.length - 1 ? 'Get started' : 'Next' }}
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import MIcon from '@/components/MIcon.vue'

const router = useRouter()
const step = ref(0)

const slides = [
  { icon: 'mark_email_read', title: 'Your mail,\none calm inbox', text: 'ScopeMail keeps your mailbox private, fast and close at hand.' },
  { icon: 'lock', title: 'Private by design', text: 'TLS 1.3 transport, encrypted vaults, and spam filtering on every message.' },
  { icon: 'bolt', title: 'Fast on any device', text: 'Instant search, offline-friendly reading, and one-tap actions.' },
]

function next() {
  if (step.value < slides.length - 1) step.value++
  else finish()
}

function finish() {
  localStorage.setItem('scopemail_onboarded', '1')
  router.replace('/login')
}
</script>
