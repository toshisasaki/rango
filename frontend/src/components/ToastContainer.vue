<template>
  <div
    class="fixed bottom-20 md:bottom-5 right-4 z-[70] flex flex-col gap-2 max-w-sm w-[calc(100vw-2rem)] pointer-events-none"
    aria-live="polite"
    aria-atomic="true"
  >
    <TransitionGroup name="toast">
      <div
        v-for="toast in toasts"
        :key="toast.id"
        class="pointer-events-auto flex items-start gap-2.5 px-4 py-3 rounded-xl border shadow-xl backdrop-blur-md text-sm"
        :class="toastClass(toast.type)"
        role="status"
      >
        <CheckCircle2 v-if="toast.type === 'success'" class="w-4 h-4 mt-0.5 shrink-0 text-emerald-400" />
        <AlertCircle v-else-if="toast.type === 'error'" class="w-4 h-4 mt-0.5 shrink-0 text-rose-400" />
        <Info v-else class="w-4 h-4 mt-0.5 shrink-0 text-sky-400" />

        <span class="flex-1 text-slate-100 leading-snug">{{ toast.message }}</span>

        <button
          type="button"
          @click="dismiss(toast.id)"
          class="text-slate-400 hover:text-slate-100 p-0.5 rounded"
          aria-label="Close notification"
        >
          <X class="w-4 h-4" />
        </button>
      </div>
    </TransitionGroup>
  </div>
</template>

<script setup lang="ts">
import { AlertCircle, CheckCircle2, Info, X } from 'lucide-vue-next'
import { useToast, type ToastMessage } from '@/composables/useToast'

const { toasts, dismiss } = useToast()

function toastClass(type: ToastMessage['type']) {
  switch (type) {
    case 'success':
      return 'bg-slate-900/95 border-emerald-500/40'
    case 'error':
      return 'bg-slate-900/95 border-rose-500/50'
    default:
      return 'bg-slate-900/95 border-sky-500/40'
  }
}
</script>

<style scoped>
.toast-enter-active,
.toast-leave-active {
  transition: all 0.2s ease;
}
.toast-enter-from,
.toast-leave-to {
  opacity: 0;
  transform: translateY(8px);
}
</style>
