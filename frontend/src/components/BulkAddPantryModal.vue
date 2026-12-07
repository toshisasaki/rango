<template>
  <BaseModal
    :is-open="isOpen"
    :title="t('bulkAdd.pantryTitle')"
    :subtitle="t('bulkAdd.pantrySubtitle')"
    size="lg"
    @close="emit('close')"
  >
    <div class="space-y-4">
      <!-- Default Attributes -->
      <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('bulkAdd.defaultCategory') }}
          </label>
          <select
            v-model="defaultCategory"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-xs text-slate-100 focus:outline-none focus:border-emerald-500"
          >
            <option v-for="cat in GROCERY_CATEGORIES" :key="cat.value" :value="cat.value">
              {{ t(`grocery.categories.${cat.key}`) }}
            </option>
          </select>
        </div>

        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('bulkAdd.defaultStatus') }}
          </label>
          <select
            v-model="defaultStatus"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-xs text-slate-100 focus:outline-none focus:border-emerald-500"
          >
            <option value="in_stock">{{ t('pantry.statusBtns.in_stock') }}</option>
            <option value="running_low">{{ t('pantry.statusBtns.running_low') }}</option>
            <option value="out_of_stock">{{ t('pantry.statusBtns.out_of_stock') }}</option>
          </select>
        </div>

        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('bulkAdd.defaultStore') }}
          </label>
          <select
            v-model="defaultStore"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-xs text-slate-100 focus:outline-none focus:border-emerald-500"
          >
            <option value="">{{ t('bulkAdd.noStore') }}</option>
            <option v-for="store in stores" :key="store.id" :value="store.name">
              {{ store.icon }} {{ store.name }}
            </option>
          </select>
        </div>
      </div>

      <!-- Multi-line Textarea -->
      <div>
        <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
          {{ t('bulkAdd.pantryLinesLabel') }}
        </label>
        <textarea
          v-model="rawText"
          rows="7"
          :placeholder="t('bulkAdd.pantryPlaceholder')"
          class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 placeholder-slate-600 focus:outline-none focus:border-emerald-500"
        />
      </div>

      <label class="flex items-center gap-2 text-xs text-slate-300 cursor-pointer select-none">
        <input
          v-model="updateExisting"
          type="checkbox"
          class="rounded border-slate-700 bg-slate-950 text-emerald-500 focus:ring-emerald-500"
        />
        <span>{{ t('bulkAdd.updateExisting') }}</span>
      </label>

      <!-- Live Parsed Preview -->
      <div
        v-if="parsedItems.length > 0"
        class="p-3 rounded-xl bg-slate-950/70 border border-slate-800 space-y-2"
      >
        <div class="text-xs font-semibold text-emerald-400">
          {{ t('bulkAdd.previewCount', { count: parsedItems.length }) }}
        </div>
        <div class="flex flex-wrap gap-1.5 max-h-28 overflow-y-auto">
          <span
            v-for="item in parsedItems"
            :key="item.name"
            class="inline-flex items-center gap-1.5 px-2 py-1 rounded-lg bg-slate-900 border border-slate-800 text-xs text-slate-200"
          >
            <span class="font-medium">{{ item.name }}</span>
            <span class="text-[10px] text-slate-400">
              {{ getCategoryLabel(item.category, t) }}
            </span>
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
import type { Store } from '@/api/types'
import { useToast } from '@/composables/useToast'
import { GROCERY_CATEGORIES, getCategoryLabel } from '@/utils/categories'
import { parsePantryLines, type PantryStatus } from '@/utils/bulkParse'

defineProps<{
  isOpen: boolean
  stores: Store[]
}>()

const emit = defineEmits<{
  close: []
  added: []
}>()

const { t } = useI18n()
const toast = useToast()

const rawText = ref('')
const defaultCategory = ref<string>('Dry Goods & Pantry')
const defaultStatus = ref<PantryStatus>('in_stock')
const defaultStore = ref('')
const updateExisting = ref(false)
const isSubmitting = ref(false)

const parsedItems = computed(() =>
  parsePantryLines(rawText.value, {
    category: defaultCategory.value,
    status: defaultStatus.value,
    defaultStore: defaultStore.value || null,
  }),
)

async function submit() {
  if (parsedItems.value.length === 0 || isSubmitting.value) return
  isSubmitting.value = true
  try {
    const res = await api.importData({
      data: { schema_version: 1, pantry: parsedItems.value },
      on_conflict: updateExisting.value ? 'update' : 'skip',
      dry_run: false,
    })
    toast.success(
      t('bulkAdd.addedToast', {
        created: res.pantry.created + res.pantry.updated,
        skipped: res.pantry.skipped,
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
