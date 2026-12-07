<template>
  <BaseModal
    :is-open="isOpen"
    :title="t('dataTransfer.title')"
    :subtitle="t('dataTransfer.subtitle')"
    size="xl"
    @close="handleClose"
  >
    <!-- Offline notice -->
    <div
      v-if="!isOnline"
      class="flex items-center gap-2 px-3 py-2.5 rounded-xl bg-amber-500/10 border border-amber-500/30 text-amber-300 text-xs"
    >
      <WifiOff class="w-4 h-4 shrink-0" />
      <span>{{ t('dataTransfer.offlineNotice') }}</span>
    </div>

    <!-- Tabs -->
    <div class="flex gap-1.5 p-1 bg-slate-950 rounded-xl border border-slate-800">
      <button
        type="button"
        @click="activeTab = 'import'"
        class="flex-1 flex items-center justify-center gap-2 py-2 px-3 rounded-lg text-xs font-semibold transition-colors"
        :class="
          activeTab === 'import'
            ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/30'
            : 'text-slate-400 hover:text-slate-200 border border-transparent'
        "
      >
        <Upload class="w-3.5 h-3.5" />
        <span>{{ t('dataTransfer.importTab') }}</span>
      </button>
      <button
        type="button"
        @click="activeTab = 'export'"
        class="flex-1 flex items-center justify-center gap-2 py-2 px-3 rounded-lg text-xs font-semibold transition-colors"
        :class="
          activeTab === 'export'
            ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/30'
            : 'text-slate-400 hover:text-slate-200 border border-transparent'
        "
      >
        <Download class="w-3.5 h-3.5" />
        <span>{{ t('dataTransfer.exportTab') }}</span>
      </button>
    </div>

    <!-- IMPORT TAB -->
    <div v-if="activeTab === 'import'" class="space-y-4">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <label
          class="inline-flex items-center gap-2 px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold border border-slate-700 cursor-pointer transition-colors"
        >
          <FileJson class="w-4 h-4 text-emerald-400" />
          <span>{{ fileName || t('dataTransfer.uploadFile') }}</span>
          <input
            ref="fileInputRef"
            type="file"
            accept=".json,application/json"
            class="hidden"
            @change="handleFileSelect"
          />
        </label>

        <button
          v-if="rawJson.trim()"
          type="button"
          @click="clearInput"
          class="text-xs text-slate-400 hover:text-slate-200 underline"
        >
          {{ t('review.clearAll') }}
        </button>
      </div>

      <div>
        <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
          {{ t('dataTransfer.pasteLabel') }}
        </label>
        <textarea
          v-model="rawJson"
          rows="8"
          spellcheck="false"
          :placeholder="JSON_PLACEHOLDER"
          class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-xs font-mono text-slate-100 placeholder-slate-600 focus:outline-none focus:border-emerald-500"
        />
      </div>

      <!-- Import Options -->
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('dataTransfer.conflictLabel') }}
          </label>
          <select
            v-model="onConflict"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-xs text-slate-100 focus:outline-none focus:border-emerald-500"
          >
            <option value="skip">{{ t('dataTransfer.conflictSkip') }}</option>
            <option value="update">{{ t('dataTransfer.conflictUpdate') }}</option>
          </select>
        </div>

        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('dataTransfer.missingIngredientLabel') }}
          </label>
          <select
            v-model="missingIngredientStatus"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-xs text-slate-100 focus:outline-none focus:border-emerald-500"
          >
            <option value="out_of_stock">{{ t('dataTransfer.missingOutOfStock') }}</option>
            <option value="in_stock">{{ t('dataTransfer.missingInStock') }}</option>
          </select>
        </div>
      </div>

      <!-- Error Banner -->
      <div
        v-if="errorMessage"
        class="px-3 py-2.5 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs"
      >
        {{ errorMessage }}
      </div>

      <!-- Dry-run / Result Summary -->
      <div
        v-if="lastResult"
        class="p-3.5 rounded-xl border space-y-3"
        :class="
          lastResult.dry_run
            ? 'bg-sky-500/10 border-sky-500/30'
            : 'bg-emerald-500/10 border-emerald-500/30'
        "
      >
        <p
          class="text-xs font-semibold"
          :class="lastResult.dry_run ? 'text-sky-300' : 'text-emerald-300'"
        >
          {{ lastResult.dry_run ? t('dataTransfer.previewBanner') : t('dataTransfer.importedBanner') }}
        </p>

        <div class="grid grid-cols-2 sm:grid-cols-4 gap-2">
          <div
            v-for="row in resultRows"
            :key="row.key"
            class="bg-slate-950/70 rounded-lg px-2.5 py-2 border border-slate-800"
          >
            <div class="text-[11px] font-semibold text-slate-300">{{ row.label }}</div>
            <div class="text-[11px] text-slate-400 mt-0.5 flex flex-wrap gap-x-2">
              <span class="text-emerald-400">+{{ row.counts.created }}</span>
              <span v-if="row.counts.updated > 0" class="text-sky-400">~{{ row.counts.updated }}</span>
              <span v-if="row.counts.skipped > 0" class="text-slate-500">={{ row.counts.skipped }}</span>
            </div>
          </div>
        </div>

        <div v-if="lastResult.warnings.length > 0" class="space-y-1 pt-1 border-t border-slate-800">
          <p class="text-[11px] font-semibold text-amber-300 uppercase tracking-wider">
            {{ t('dataTransfer.warningsTitle') }}
          </p>
          <ul class="list-disc list-inside text-xs text-amber-200/90 space-y-0.5">
            <li v-for="(warning, idx) in lastResult.warnings" :key="idx">{{ warning }}</li>
          </ul>
        </div>
      </div>
    </div>

    <!-- EXPORT & TEMPLATES TAB -->
    <div v-else class="space-y-3">
      <div class="p-4 rounded-xl bg-slate-950/70 border border-slate-800 space-y-3">
        <div>
          <h3 class="text-sm font-bold text-slate-100">{{ t('dataTransfer.exportCardTitle') }}</h3>
          <p class="text-xs text-slate-400 mt-0.5">{{ t('dataTransfer.exportCardDesc') }}</p>
        </div>
        <button
          type="button"
          :disabled="!isOnline || isExporting"
          @click="downloadBackup"
          class="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-emerald-500 hover:bg-emerald-400 disabled:opacity-50 text-slate-950 font-semibold text-xs transition-colors"
        >
          <Download class="w-4 h-4" />
          <span>{{ t('dataTransfer.downloadBackup') }}</span>
        </button>
      </div>

      <div class="p-4 rounded-xl bg-slate-950/70 border border-slate-800 space-y-3">
        <div>
          <h3 class="text-sm font-bold text-slate-100">{{ t('dataTransfer.templateCardTitle') }}</h3>
          <p class="text-xs text-slate-400 mt-0.5">{{ t('dataTransfer.templateCardDesc') }}</p>
        </div>
        <div class="flex flex-wrap gap-2">
          <button
            type="button"
            :disabled="!isOnline || isExporting"
            @click="downloadTemplate"
            class="inline-flex items-center gap-2 px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 disabled:opacity-50 text-slate-100 font-semibold text-xs border border-slate-700 transition-colors"
          >
            <FileJson class="w-4 h-4 text-emerald-400" />
            <span>{{ t('dataTransfer.downloadTemplate') }}</span>
          </button>

          <button
            type="button"
            @click="copyAiPrompt"
            class="inline-flex items-center gap-2 px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-100 font-semibold text-xs border border-slate-700 transition-colors"
          >
            <Sparkles class="w-4 h-4 text-amber-400" />
            <span>{{ t('dataTransfer.copyAiPrompt') }}</span>
          </button>
        </div>
      </div>
    </div>

    <template #footer>
      <button
        type="button"
        @click="handleClose"
        class="px-4 py-2 rounded-xl text-xs font-semibold text-slate-300 hover:bg-slate-800 transition-colors"
      >
        {{ t('common.close') }}
      </button>

      <template v-if="activeTab === 'import'">
        <button
          type="button"
          data-testid="dry-run-btn"
          :disabled="!isOnline || isBusy || !rawJson.trim()"
          @click="runImport(true)"
          class="px-4 py-2 rounded-xl text-xs font-semibold bg-slate-800 hover:bg-slate-700 disabled:opacity-50 text-slate-100 border border-slate-700 transition-colors"
        >
          {{ isPreviewing ? t('dataTransfer.previewing') : t('dataTransfer.previewBtn') }}
        </button>

        <button
          type="button"
          data-testid="import-submit-btn"
          :disabled="!isOnline || isBusy || !rawJson.trim()"
          @click="runImport(false)"
          class="px-4 py-2 rounded-xl text-xs font-semibold bg-emerald-500 hover:bg-emerald-400 disabled:opacity-50 text-slate-950 shadow-lg shadow-emerald-500/20 transition-colors"
        >
          {{ isImporting ? t('dataTransfer.importing') : t('dataTransfer.importBtn') }}
        </button>
      </template>
    </template>
  </BaseModal>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { Download, FileJson, Sparkles, Upload, WifiOff } from 'lucide-vue-next'
import BaseModal from '@/components/BaseModal.vue'
import { api } from '@/api/client'
import type { DataImportResult, DataTransferPayload, EntityImportCounts } from '@/api/types'
import { useOfflineSync } from '@/composables/useOfflineSync'
import { useToast } from '@/composables/useToast'
import { useCatalogStore } from '@/stores/catalogStore'

defineProps<{
  isOpen: boolean
}>()

const emit = defineEmits<{
  close: []
  imported: [result: DataImportResult]
}>()

const { t } = useI18n()
const toast = useToast()
const catalog = useCatalogStore()
const { isOnline } = useOfflineSync()

const activeTab = ref<'import' | 'export'>('import')
const rawJson = ref('')
const fileName = ref('')
const fileInputRef = ref<HTMLInputElement | null>(null)
const onConflict = ref<'skip' | 'update'>('skip')
const missingIngredientStatus = ref<'out_of_stock' | 'in_stock'>('out_of_stock')
const isPreviewing = ref(false)
const isImporting = ref(false)
const isExporting = ref(false)
const errorMessage = ref('')
const lastResult = ref<DataImportResult | null>(null)

const isBusy = computed(() => isPreviewing.value || isImporting.value)

const JSON_PLACEHOLDER = `{
  "schema_version": 1,
  "pantry": [{ "name": "Olive Oil", "category": "Dry Goods & Pantry", "status": "in_stock" }],
  "recipes": [],
  "freezer": []
}`

const ENTITY_KEYS = [
  'stores',
  'staples',
  'family_members',
  'tags',
  'pantry',
  'recipes',
  'freezer',
] as const

const resultRows = computed(() => {
  if (!lastResult.value) return []
  return ENTITY_KEYS.map((key) => ({
    key,
    label: t(`dataTransfer.counts.${key}`),
    counts: lastResult.value![key] as EntityImportCounts,
  }))
})

function handleClose() {
  errorMessage.value = ''
  emit('close')
}

function clearInput() {
  rawJson.value = ''
  fileName.value = ''
  errorMessage.value = ''
  lastResult.value = null
  if (fileInputRef.value) {
    fileInputRef.value.value = ''
  }
}

async function handleFileSelect(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  fileName.value = file.name
  errorMessage.value = ''
  lastResult.value = null
  rawJson.value = await file.text()
}

function parseInputPayload(): DataTransferPayload | null {
  const trimmed = rawJson.value.trim()
  if (!trimmed) {
    errorMessage.value = t('dataTransfer.emptyPayload')
    return null
  }
  try {
    const parsed = JSON.parse(trimmed)
    if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) {
      errorMessage.value = t('dataTransfer.invalidJson')
      return null
    }
    return parsed as DataTransferPayload
  } catch {
    errorMessage.value = t('dataTransfer.invalidJson')
    return null
  }
}

async function runImport(dryRun: boolean) {
  errorMessage.value = ''
  const data = parseInputPayload()
  if (!data) return

  if (dryRun) {
    isPreviewing.value = true
  } else {
    isImporting.value = true
  }

  try {
    const result = await api.importData({
      data,
      on_conflict: onConflict.value,
      missing_ingredient_status: missingIngredientStatus.value,
      dry_run: dryRun,
    })
    lastResult.value = result

    if (!dryRun) {
      const totals = ENTITY_KEYS.reduce(
        (acc, key) => {
          acc.created += result[key].created
          acc.updated += result[key].updated
          return acc
        },
        { created: 0, updated: 0 },
      )
      catalog.invalidateAll()
      toast.success(t('dataTransfer.importSuccessToast', totals))
      emit('imported', result)
    }
  } catch (err) {
    errorMessage.value = err instanceof Error ? err.message : String(err)
  } finally {
    isPreviewing.value = false
    isImporting.value = false
  }
}

function triggerJsonDownload(payload: DataTransferPayload, filename: string) {
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  a.click()
  URL.revokeObjectURL(url)
}

async function downloadBackup() {
  isExporting.value = true
  try {
    const data = await api.exportData()
    const today = new Date().toISOString().slice(0, 10)
    triggerJsonDownload(data, `rango-backup-${today}.json`)
    toast.success(t('dataTransfer.backupDownloaded'))
  } catch (err) {
    toast.error(err instanceof Error ? err.message : String(err))
  } finally {
    isExporting.value = false
  }
}

async function downloadTemplate() {
  isExporting.value = true
  try {
    const data = await api.getDataTemplate()
    triggerJsonDownload(data, 'rango-template.json')
    toast.success(t('dataTransfer.templateDownloaded'))
  } catch (err) {
    toast.error(err instanceof Error ? err.message : String(err))
  } finally {
    isExporting.value = false
  }
}

const AI_PROMPT_TEMPLATE = `Convert my pantry items, frozen items, and recipes into a single valid JSON object matching this exact schema (return JSON only, no markdown fences):

{
  "schema_version": 1,
  "stores": [{ "name": "Supermarket", "icon": "🛒", "is_default": true }],
  "tags": [{ "name": "Dinner", "is_category_tag": true }],
  "pantry": [
    {
      "name": "Olive Oil",
      "category": "Produce | Dairy & Chilled | Meat & Seafood | Bakery | Dry Goods & Pantry | Frozen | Household & Hygiene | Other",
      "status": "in_stock | running_low | out_of_stock",
      "default_store": "Supermarket"
    }
  ],
  "recipes": [
    {
      "title": "Recipe Name",
      "description": "Short summary",
      "prep_time_min": 15,
      "cook_time_min": 30,
      "instructions": "1. Step one\\n2. Step two",
      "tags": ["Dinner"],
      "ingredients": [
        { "name": "Ingredient Name", "display_amount": "500g", "category": "Meat & Seafood" }
      ]
    }
  ],
  "freezer": [
    { "name": "Frozen Meal Name", "quantity": 2, "date_frozen": "YYYY-MM-DD", "recipe": "Optional matching recipe title" }
  ]
}

Here are my notes:
`

async function copyAiPrompt() {
  try {
    await navigator.clipboard.writeText(AI_PROMPT_TEMPLATE)
    toast.success(t('dataTransfer.aiPromptCopied'))
  } catch {
    rawJson.value = AI_PROMPT_TEMPLATE
    activeTab.value = 'import'
  }
}
</script>
