<template>
  <div class="p-4 sm:p-6 space-y-6">
    <!-- Header -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-bold text-slate-100 flex items-center gap-2.5">
          <Snowflake class="w-6 h-6 text-sky-400" />
          <span>{{ t('freezer.title') }}</span>
        </h1>
        <p class="text-slate-400 text-sm mt-0.5">{{ t('freezer.subtitle') }}</p>
      </div>

      <div class="flex flex-wrap items-center gap-2 self-start">
        <button
          type="button"
          @click="isBulkModalOpen = true"
          class="flex items-center justify-center gap-2 px-3.5 py-2.5 bg-slate-800 hover:bg-slate-700 text-slate-100 font-semibold text-sm rounded-xl border border-slate-700 transition-colors"
        >
          <ListPlus class="w-4 h-4 text-sky-400" />
          <span>{{ t('bulkAdd.buttonLabel') }}</span>
        </button>

        <button
          type="button"
          @click="openAddModal"
          class="flex items-center justify-center gap-2 px-4 py-2.5 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold text-sm rounded-xl shadow-lg shadow-emerald-500/20 transition-colors"
        >
          <Plus class="w-4 h-4" />
          <span>{{ t('freezer.addFrozenItem') }}</span>
        </button>
      </div>
    </div>

    <!-- Loading / Empty -->
    <div v-if="isLoading" class="text-center py-12 text-slate-400 text-sm">
      {{ t('common.loading') }}
    </div>

    <div
      v-else-if="freezerItems.length === 0"
      class="text-center py-12 bg-slate-900/40 rounded-2xl border border-slate-800 space-y-2"
    >
      <Snowflake class="w-10 h-10 text-slate-600 mx-auto" />
      <p class="text-slate-400 text-sm">{{ t('freezer.emptyState') }}</p>
    </div>

    <!-- Items Grid -->
    <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      <div
        v-for="item in freezerItems"
        :key="item.id"
        class="bg-slate-900 border border-slate-800 rounded-2xl p-5 flex flex-col justify-between space-y-4 shadow-sm hover:border-slate-700 transition-all"
      >
        <div class="space-y-1">
          <div class="flex items-start justify-between gap-2">
            <h3 class="font-bold text-slate-100 text-lg">{{ item.name }}</h3>
            <button
              type="button"
              @click="itemToDelete = item"
              class="text-slate-400 hover:text-rose-400 p-1.5 rounded-lg hover:bg-slate-800"
              :aria-label="t('common.delete')"
            >
              <Trash2 class="w-4 h-4" />
            </button>
          </div>
          <p class="text-xs text-slate-400 flex items-center gap-1.5">
            <Calendar class="w-3.5 h-3.5 text-slate-500" />
            <span>{{ t('freezer.dateFrozen') }}: {{ item.date_frozen }}</span>
          </p>
        </div>

        <!-- Quantity Adjuster -->
        <div class="flex items-center justify-between pt-3 border-t border-slate-800">
          <span class="text-xs font-semibold uppercase tracking-wider text-slate-400">
            {{ t('freezer.portionCount') }}
          </span>
          <div class="flex items-center gap-3 bg-slate-950 px-3 py-1.5 rounded-xl border border-slate-800">
            <button
              type="button"
              @click="updateQuantity(item, -1)"
              class="w-7 h-7 rounded-lg bg-slate-800 text-slate-300 font-bold hover:bg-slate-700 flex items-center justify-center"
              :aria-label="t('common.delete')"
            >
              <Minus class="w-3.5 h-3.5" />
            </button>
            <span class="font-bold text-emerald-400 text-base w-5 text-center">{{ item.quantity }}</span>
            <button
              type="button"
              @click="updateQuantity(item, 1)"
              class="w-7 h-7 rounded-lg bg-slate-800 text-slate-300 font-bold hover:bg-slate-700 flex items-center justify-center"
              :aria-label="t('freezer.addFrozenItem')"
            >
              <Plus class="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Add Freezer Item Modal -->
    <BaseModal
      :is-open="isAddModalOpen"
      :title="t('freezer.createTitle')"
      size="sm"
      @close="isAddModalOpen = false"
    >
      <div class="space-y-3">
        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('freezer.itemNameLabel') }}
          </label>
          <input
            v-model="form.name"
            type="text"
            :placeholder="t('freezer.itemNamePlaceholder')"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          />
        </div>
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
              {{ t('freezer.quantityLabel') }}
            </label>
            <input
              v-model.number="form.quantity"
              type="number"
              min="1"
              class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
            />
          </div>
          <div>
            <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
              {{ t('freezer.dateFrozenLabel') }}
            </label>
            <input
              v-model="form.date_frozen"
              type="date"
              class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
            />
          </div>
        </div>
      </div>

      <template #footer>
        <button
          type="button"
          @click="isAddModalOpen = false"
          class="px-4 py-2 rounded-xl text-xs font-medium text-slate-300 bg-slate-800 hover:bg-slate-700"
        >
          {{ t('common.cancel') }}
        </button>
        <button
          type="button"
          @click="createFreezerItem"
          class="px-4 py-2 rounded-xl text-xs font-semibold bg-emerald-500 hover:bg-emerald-400 text-slate-950"
        >
          {{ t('common.save') }}
        </button>
      </template>
    </BaseModal>

    <!-- Bulk Add Freezer Modal -->
    <BulkAddFreezerModal
      :is-open="isBulkModalOpen"
      @close="isBulkModalOpen = false"
      @added="loadData"
    />

    <!-- Delete Confirmation -->
    <ConfirmDialog
      :is-open="Boolean(itemToDelete)"
      :title="t('common.confirmDeleteTitle')"
      :message="t('freezer.deleteConfirm', { name: itemToDelete?.name || '' })"
      :confirm-label="t('common.delete')"
      danger
      @cancel="itemToDelete = null"
      @confirm="executeDelete"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { Calendar, ListPlus, Minus, Plus, Snowflake, Trash2 } from 'lucide-vue-next'
import type { FreezerItem } from '@/api/types'
import { api } from '@/api/client'
import BaseModal from '@/components/BaseModal.vue'
import BulkAddFreezerModal from '@/components/BulkAddFreezerModal.vue'
import ConfirmDialog from '@/components/ConfirmDialog.vue'
import { useToast } from '@/composables/useToast'
import { useCatalogStore } from '@/stores/catalogStore'
import { formatLocalDate } from '@/utils/date'

const { t } = useI18n()
const toast = useToast()
const catalog = useCatalogStore()

const freezerItems = ref<FreezerItem[]>([])
const isLoading = ref(false)
const isAddModalOpen = ref(false)
const isBulkModalOpen = ref(false)
const itemToDelete = ref<FreezerItem | null>(null)

const form = ref({
  name: '',
  quantity: 2,
  date_frozen: formatLocalDate(new Date()),
})

onMounted(async () => {
  await loadData()
})

async function loadData() {
  isLoading.value = true
  try {
    freezerItems.value = await catalog.fetchFreezerItems(true)
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  } finally {
    isLoading.value = false
  }
}

async function updateQuantity(item: FreezerItem, delta: number) {
  const newQty = item.quantity + delta
  if (newQty <= 0) {
    itemToDelete.value = item
    return
  }
  const prevQty = item.quantity
  item.quantity = newQty
  try {
    await api.updateFreezerItem(item.id, { quantity: newQty })
  } catch (err) {
    item.quantity = prevQty
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

async function executeDelete() {
  const target = itemToDelete.value
  if (!target) return
  itemToDelete.value = null
  try {
    await api.deleteFreezerItem(target.id)
    toast.success(t('freezer.itemDeleted'))
    await loadData()
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

function openAddModal() {
  form.value = {
    name: '',
    quantity: 2,
    date_frozen: formatLocalDate(new Date()),
  }
  isAddModalOpen.value = true
}

async function createFreezerItem() {
  if (!form.value.name.trim()) return
  try {
    await api.createFreezerItem({
      name: form.value.name.trim(),
      quantity: Math.max(1, form.value.quantity || 1),
      date_frozen: form.value.date_frozen || undefined,
    })
    isAddModalOpen.value = false
    toast.success(t('freezer.itemAdded'))
    await loadData()
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}
</script>
