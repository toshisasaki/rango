<template>
  <BaseModal :is-open="isOpen" :title="title" size="sm" @close="emit('cancel')">
    <p class="text-sm text-slate-300 leading-relaxed">{{ message }}</p>

    <label
      v-if="checkboxLabel"
      class="flex items-center gap-2.5 p-3 rounded-xl bg-slate-950/80 border border-slate-800 cursor-pointer text-xs text-slate-200"
    >
      <input
        type="checkbox"
        :checked="checkboxValue"
        @change="emit('update:checkboxValue', ($event.target as HTMLInputElement).checked)"
        class="w-4 h-4 rounded accent-emerald-500"
      />
      <span>{{ checkboxLabel }}</span>
    </label>

    <template #footer>
      <button
        type="button"
        @click="emit('cancel')"
        class="px-4 py-2 rounded-xl text-xs font-medium text-slate-300 hover:text-white bg-slate-800 hover:bg-slate-700 transition-colors"
      >
        {{ cancelLabel || t('common.cancel') }}
      </button>
      <button
        type="button"
        @click="emit('confirm')"
        class="px-4 py-2 rounded-xl text-xs font-semibold shadow-md transition-colors"
        :class="
          danger
            ? 'bg-rose-500 hover:bg-rose-400 text-white'
            : 'bg-emerald-500 hover:bg-emerald-400 text-slate-950'
        "
      >
        {{ confirmLabel || t('common.confirm') }}
      </button>
    </template>
  </BaseModal>
</template>

<script setup lang="ts">
import { useI18n } from 'vue-i18n'
import BaseModal from './BaseModal.vue'

withDefaults(
  defineProps<{
    isOpen: boolean
    title: string
    message: string
    confirmLabel?: string
    cancelLabel?: string
    danger?: boolean
    checkboxLabel?: string
    checkboxValue?: boolean
  }>(),
  {
    confirmLabel: undefined,
    cancelLabel: undefined,
    danger: false,
    checkboxLabel: undefined,
    checkboxValue: false,
  },
)

const emit = defineEmits<{
  confirm: []
  cancel: []
  'update:checkboxValue': [value: boolean]
}>()

const { t } = useI18n()
</script>
