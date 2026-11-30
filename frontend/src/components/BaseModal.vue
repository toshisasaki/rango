<template>
  <Teleport to="body">
    <div
      v-if="isOpen"
      class="fixed inset-0 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4 z-50 overflow-y-auto"
      role="dialog"
      aria-modal="true"
      :aria-labelledby="titleId"
      @click.self="emit('close')"
    >
      <div
        class="bg-slate-900 border border-slate-800 rounded-2xl p-6 w-full shadow-2xl space-y-4 my-auto"
        :class="maxWidthClass"
      >
        <div class="flex items-start justify-between gap-3 border-b border-slate-800 pb-3">
          <div>
            <h2 :id="titleId" class="text-lg font-bold text-slate-100">{{ title }}</h2>
            <p v-if="subtitle" class="text-xs text-slate-400 mt-0.5">{{ subtitle }}</p>
          </div>
          <button
            type="button"
            @click="emit('close')"
            class="p-1.5 rounded-lg text-slate-400 hover:text-slate-100 hover:bg-slate-800 transition-colors"
            :aria-label="t('common.close')"
          >
            <X class="w-4 h-4" />
          </button>
        </div>

        <slot />

        <div v-if="$slots.footer" class="flex items-center justify-end gap-2 pt-3 border-t border-slate-800">
          <slot name="footer" />
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
import { computed, onMounted, onUnmounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { X } from 'lucide-vue-next'

const props = withDefaults(
  defineProps<{
    isOpen: boolean
    title: string
    subtitle?: string
    size?: 'sm' | 'md' | 'lg' | 'xl'
  }>(),
  {
    subtitle: undefined,
    size: 'md',
  },
)

const emit = defineEmits<{ close: [] }>()
const { t } = useI18n()

const titleId = `modal-title-${Math.random().toString(36).slice(2, 9)}`

const maxWidthClass = computed(() => {
  switch (props.size) {
    case 'sm':
      return 'max-w-sm'
    case 'lg':
      return 'max-w-xl'
    case 'xl':
      return 'max-w-2xl'
    default:
      return 'max-w-md'
  }
})

function onKeyDown(e: KeyboardEvent) {
  if (props.isOpen && e.key === 'Escape') {
    emit('close')
  }
}

onMounted(() => window.addEventListener('keydown', onKeyDown))
onUnmounted(() => window.removeEventListener('keydown', onKeyDown))
</script>
