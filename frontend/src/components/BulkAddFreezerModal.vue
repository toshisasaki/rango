<template>
  <BaseModal
    :is-open="isOpen"
    :title="t('bulkAdd.freezerTitle')"
    :subtitle="t('bulkAdd.freezerSubtitle')"
    size="lg"
    @close="emit('close')"
  >
    <div class="space-y-4">
      <div>
        <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
          {{ t('bulkAdd.defaultDate') }}
        </label>
        <input
          v-model="defaultDate"
          type="date"
          class="w-full sm:w-56 px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-xs text-slate-100 focus:outline-none focus:border-emerald-500"
        />
      </div>

      <div>
        <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
          {{ t('bulkAdd.freezerLinesLabel') }}
        </label>
        <textarea
          v-model="rawText"
          rows="7"
          :placeholder="t('bulkAdd.freezerPlaceholder')"
          class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 placeholder-slate-600 focus:outline-none focus:border-emerald-500"
        />
      </div>

      <!-- Live Parsed Preview -->
      <div
        v-if="parsedItems.length > 0"
        class="p-3 rounded-xl bg-slate-950/70 border border-slate-800 space-y-2"
      >
        <div class="text-xs font-semibold text-sky-400">
          {{ t('bulkAdd.previewCount', { count: parsedItems.length }) }}
        </div>
        <div class="flex flex-wrap gap-1.5 max-h-28 overflow-y-auto">
          <span
            v-for="(item, idx) in parsedItems"
            :key="`${item.name}-${idx}`"
            class="inline-flex items-center gap-1.5 px-2 py-1 rounded-lg bg-slate-900 border border-slate-800 text-xs text-slate-200"
          >
            <span class="font-medium">{{ item.name }}</span>
            <span class="text-[11px] font-bold text-emerald-400">×{{ item.quantity }}</span>
            <span class="text-[10px] text-slate-400">{{ item.date_frozen }}</span>
          </span>
        </div>
      </div>
    </div>

    <template #footer>
      <button
        type="button"
        @click="emit('close')"
        class="px-4 py-2 rounded-xl text-xs font-semibold text-slate-300 hover:bg-slate-800 transition-colors"
      >
        {{ t('common.cancel') }}
      </button>
      <button
        type="button"
        :disabled="parsedItems.length === 0 || isSubmitting"
        @click="submit"
        class="px-4 py-2 rounded-xl text-xs font-semibold bg-emerald-500 hover:bg-emerald-400 disabled:opacity-50 text-slate-950 shadow-lg shadow-emerald-500/20 transition-colors"
      >
        {{
          isSubmitting
            ? t('bulkAdd.adding')
            : t('bulkAdd.submitBtn', { count: parsedItems.length })
        }}
      </button>
    </template>
  </BaseModal>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import BaseModal from '@/components/BaseModal.vue'
import { api } from '@/api/client'
import { useToast } from '@/composables/useToast'
import { parseFreezerLines } from '@/utils/bulkParse'
import { formatLocalDate } from '@/utils/date'

defineProps<{
  isOpen: boolean
}>()

const emit = defineEmits<{
  close: []
  added: []
}>()

const { t } = useI18n()
const toast = useToast()

const rawText = ref('')
const defaultDate = ref(formatLocalDate(new Date()))
const isSubmitting = ref(false)

const parsedItems = computed(() => parseFreezerLines(rawText.value, defaultDate.value))

async function submit() {
  if (parsedItems.value.length === 0 || isSubmitting.value) return
  isSubmitting.value = true
  try {
    const res = await api.importData({
      data: { schema_version: 1, freezer: parsedItems.value },
      on_conflict: 'update',
      dry_run: false,
    })
    toast.success(
      t('bulkAdd.addedToast', {
        created: res.freezer.created + res.freezer.updated,
        skipped: res.freezer.skipped,
      }),
    )
    rawText.value = ''
    emit('added')
    emit('close')
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  } finally {
    isSubmitting.value = false
  }
}
</script>
