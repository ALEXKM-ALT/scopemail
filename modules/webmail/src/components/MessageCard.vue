<template>
  <div class="relative overflow-hidden rounded-lg">
    <div v-if="swipeOffset <= -140" class="absolute inset-0 flex items-center justify-start pl-4 bg-warning">
      <MIcon name="schedule" :size="20" class="text-white" :filled="true" />
      <span class="text-white text-label-md ml-2">Snooze</span>
    </div>
    <div v-else-if="swipeOffset < -30" class="absolute inset-0 flex items-center justify-start pl-4 bg-primary">
      <MIcon name="star" :size="20" class="text-white" :filled="true" />
      <span class="text-white text-label-md ml-2">Star</span>
    </div>
    <div v-if="swipeOffset > 30" class="absolute inset-0 flex items-center justify-end pr-4 bg-surface-container">
      <span class="text-on-surface text-label-md mr-2">Archive</span>
      <MIcon name="archive" :size="20" class="text-on-surface" />
    </div>

    <article
      class="group relative rounded-lg border transition-colors cursor-pointer"
      :class="m.unread ? 'border-primary/20 bg-primary-tint/40' : 'border-divider bg-surface-container-lowest hover:bg-surface-1'"
      :style="{ transform: `translateX(${swipeOffset}px)`, transition: isSwiping ? 'none' : 'transform 0.24s ease' }"
      @click="handleClick"
      @touchstart="onTouchStart"
      @touchmove="onTouchMove"
      @touchend="onTouchEnd"
    >
      <div class="flex gap-3 p-3">
        <div class="relative w-8 h-8 rounded-full bg-primary-tint flex items-center justify-center text-primary text-[11px] font-semibold shrink-0">
          {{ m.senderInitials }}
          <span v-if="m.unread" class="absolute -top-0.5 -right-0.5 w-2 h-2 rounded-full bg-primary ring-2 ring-surface-container-lowest"></span>
        </div>

        <div class="flex-1 min-w-0">
          <div class="flex items-start justify-between gap-2">
            <div class="flex items-center gap-1.5 min-w-0">
              <span class="text-label-lg truncate" :class="m.unread ? 'text-on-surface font-semibold' : 'text-on-surface'">{{ m.senderName }}</span>
              <span v-if="m.senderRole" class="text-body-sm text-muted truncate">· {{ m.senderRole }}</span>
            </div>
            <div class="flex items-center gap-0.5 shrink-0 -mt-0.5">
              <span class="text-label-sm" :class="m.unread ? 'text-primary font-semibold' : 'text-muted'">{{ m.time }}</span>
              <button
                class="w-7 h-7 flex items-center justify-center rounded-md transition-colors"
                :class="m.starred ? 'text-warning hover:bg-warning/10' : 'text-muted/60 hover:text-warning hover:bg-warning/10'"
                type="button"
                :aria-label="m.starred ? 'Unstar message' : 'Star message'"
                @click.stop="tap(); $emit('star', m.id)"
              >
                <MIcon name="star" :size="16" :filled="m.starred" />
              </button>
              <button
                class="w-7 h-7 flex items-center justify-center rounded-md text-muted/60 hover:text-on-surface hover:bg-surface-container transition-colors"
                title="Snooze"
                type="button"
                @click.stop="tap(); $emit('snooze', m.id)"
              >
                <MIcon name="schedule" :size="16" />
              </button>
            </div>
          </div>

          <h2 class="truncate mt-0.5" :class="m.unread ? 'text-body-md font-semibold text-on-surface' : 'text-body-md text-on-surface'">{{ m.subject }}</h2>
          <p v-if="m.snippet" class="text-body-sm text-muted leading-snug mt-0.5" :class="m.unread ? 'line-clamp-2' : 'line-clamp-1'">{{ m.snippet }}</p>

          <div class="flex flex-wrap items-center gap-1.5 mt-2">
            <span
              v-if="m.spfPass && m.dkimPass"
              class="inline-flex items-center gap-1 px-1.5 h-5 rounded-md bg-success-tint text-success-text text-[11px] font-medium"
            >
              <MIcon name="verified_user" :size="12" :filled="true" />
              <span>SPF &amp; DKIM</span>
            </span>
            <span
              v-if="m.priority === 'high'"
              class="inline-flex items-center gap-1 px-1.5 h-5 rounded-md bg-error-container text-on-error-container text-[11px] font-medium"
            >
              <MIcon name="bolt" :size="12" />
              <span>High priority</span>
            </span>
            <span
              v-if="m.category === 'action'"
              class="inline-flex items-center px-1.5 h-5 rounded-md bg-surface-container text-on-surface-variant text-[11px] font-medium"
            >
              Action needed
            </span>
            <div
              v-if="m.attachment || m.has_attachments"
              class="inline-flex items-center gap-1 px-1.5 h-5 rounded-md bg-surface-container text-on-surface-variant text-[11px] ml-auto max-w-[180px]"
            >
              <MIcon :name="m.attachment?.type === 'pdf' ? 'picture_as_pdf' : 'attach_file'" :size="13" />
              <span class="truncate">{{ m.attachment?.name || 'Attachment' }}</span>
            </div>
          </div>
        </div>
      </div>
    </article>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import MIcon from './MIcon.vue'
import { tap } from '@/utils/native'

const props = defineProps({
  m: { type: Object, required: true }
})

const emit = defineEmits(['open', 'star', 'archive', 'snooze'])

// Swipe gesture state
const swipeOffset = ref(0)
const isSwiping = ref(false)
let touchStartX = 0
let touchStartY = 0
let swiping = false

function handleClick() {
  if (!isSwiping.value && Math.abs(swipeOffset.value) < 10) {
    emit('open', props.m.id)
  }
}

function onTouchStart(e) {
  touchStartX = e.touches[0].clientX
  touchStartY = e.touches[0].clientY
  swiping = false
}

function onTouchMove(e) {
  const currentX = e.touches[0].clientX
  const currentY = e.touches[0].clientY
  const diffX = currentX - touchStartX
  const diffY = currentY - touchStartY
  
  // Only start swiping if horizontal movement is dominant
  if (!swiping && Math.abs(diffX) > 10 && Math.abs(diffX) > Math.abs(diffY) * 1.5) {
    swiping = true
    isSwiping.value = true
  }
  
  if (swiping) {
    e.preventDefault()
    swipeOffset.value = diffX
  }
}

function onTouchEnd() {
  if (swiping) {
    if (swipeOffset.value > 80) {
      // Swipe right - archive
      emit('archive', props.m.id)
    } else if (swipeOffset.value <= -140) {
      // Far swipe left - snooze
      emit('snooze', props.m.id)
    } else if (swipeOffset.value < -80) {
      // Swipe left - star
      emit('star', props.m.id)
    }
    swipeOffset.value = 0
    isSwiping.value = false
    swiping = false
  }
}
</script>
