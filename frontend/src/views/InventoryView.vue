<template>
  <div class="p-4 sm:p-6 space-y-6">
    <!-- Header -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-bold text-slate-100 flex items-center gap-2.5">
          <Package class="w-6 h-6 text-emerald-400" />
          <span>{{ t('pantry.title') }}</span>
        </h1>
        <p class="text-slate-400 text-sm mt-0.5">{{ t('pantry.subtitle') }}</p>
      </div>

      <div class="flex flex-wrap items-center gap-2 self-start">
        <button
          type="button"
          @click="isBulkModalOpen = true"
          class="flex items-center justify-center gap-2 px-3.5 py-2.5 bg-slate-800 hover:bg-slate-700 text-slate-100 font-semibold text-sm rounded-xl border border-slate-700 transition-colors"
        >
          <ListPlus class="w-4 h-4 text-emerald-400" />
          <span>{{ t('bulkAdd.buttonLabel') }}</span>
        </button>

        <button
          type="button"
          @click="openModal()"
          class="flex items-center justify-center gap-2 px-4 py-2.5 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold text-sm rounded-xl shadow-lg shadow-emerald-500/20 transition-colors"
        >
          <Plus class="w-4 h-4" />
          <span>{{ t('pantry.newIngredient') }}</span>
        </button>
      </div>
    </div>

    <!-- Search & Filter Bar -->
    <div class="flex flex-col sm:flex-row gap-3">
      <div class="relative flex-1">
        <Search class="w-4 h-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
        <input
          v-model="search"
          type="text"
          :placeholder="t('pantry.searchPlaceholder')"
          class="w-full pl-9 pr-4 py-2 rounded-xl bg-slate-900 border border-slate-800 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-emerald-500"
        />
      </div>

      <div class="flex items-center gap-2 overflow-x-auto pb-1 sm:pb-0">
        <button
          v-for="st in ['all', 'out_of_stock', 'running_low', 'in_stock']"
          :key="st"
          type="button"
          @click="statusFilter = st"
          class="px-3 py-1.5 rounded-lg text-xs font-semibold uppercase tracking-wider border transition-all whitespace-nowrap"
          :class="[
            statusFilter === st
              ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40'
              : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-slate-200',
          ]"
        >
          {{ t(`pantry.filters.${st}`) }}
        </button>
      </div>
    </div>

    <!-- Loading / Empty -->
    <div v-if="isLoading" class="text-center py-12 text-slate-400 text-sm">
      {{ t('common.loading') }}
    </div>

    <div
      v-else-if="filteredInventory.length === 0"
      class="text-center py-12 bg-slate-900/50 rounded-2xl border border-slate-800 space-y-2"
    >
      <Package class="w-10 h-10 text-slate-600 mx-auto" />
      <p class="text-slate-400 text-sm">{{ t('pantry.emptyState') }}</p>
    </div>

    <!-- Inventory Cards -->
    <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
      <div
        v-for="item in filteredInventory"
        :key="item.id"
        class="bg-slate-900 border border-slate-800 rounded-2xl p-4 flex flex-col justify-between space-y-3 shadow-sm hover:border-slate-700 transition-all"
      >
        <div class="flex items-start justify-between gap-2">
          <div class="min-w-0">
            <h3 class="font-bold text-slate-100 text-base truncate">{{ item.ingredient?.name }}</h3>
            <div class="flex flex-wrap items-center gap-1.5 mt-1">
              <span class="text-xs text-slate-400">
                {{ getCategoryLabel(item.ingredient?.category, t) }}
              </span>
              <span
                v-if="item.ingredient?.default_store"
                class="inline-flex items-center gap-1 text-[11px] px-2 py-0.5 rounded-md bg-slate-800 text-slate-300 border border-slate-700"
              >
                <StoreIcon class="w-3 h-3 text-emerald-400" />
                {{ item.ingredient.default_store.name }}
              </span>
            </div>
          </div>

          <div class="flex items-center gap-1 shrink-0">
            <span
              class="px-2 py-0.5 rounded-lg text-[10px] font-bold uppercase tracking-wider border"
              :class="statusBadgeClass(item.status)"
            >
              {{ t(`pantry.statusBtns.${item.status}`) }}
            </span>

            <button
              type="button"
              @click="openModal(item)"
              class="p-1.5 rounded-lg text-slate-400 hover:text-slate-100 hover:bg-slate-800 transition-colors"
              :aria-label="t('pantry.editLabel')"
              :title="t('pantry.editLabel')"
            >
              <Pencil class="w-3.5 h-3.5" />
            </button>

            <button
              type="button"
              @click="confirmDeleteTarget = item"
              class="p-1.5 rounded-lg text-slate-400 hover:text-rose-400 hover:bg-slate-800 transition-colors"
              :aria-label="t('pantry.deleteLabel')"
              :title="t('pantry.deleteLabel')"
            >
              <Trash2 class="w-3.5 h-3.5" />
            </button>
          </div>
        </div>

        <!-- Rapid Toggle Status Button Row -->
        <div class="grid grid-cols-3 gap-1.5 pt-2 border-t border-slate-800">
          <button
            type="button"
            @click="setStatus(item, 'in_stock')"
            class="py-1.5 rounded-lg text-[11px] font-semibold transition-all border"
            :class="
              item.status === 'in_stock'
                ? 'bg-emerald-500/25 text-emerald-300 border-emerald-500'
                : 'bg-slate-950 text-slate-400 border-slate-800 hover:bg-slate-800'
            "
          >
            {{ t('pantry.statusBtns.in_stock') }}
          </button>
          <button
            type="button"
            @click="setStatus(item, 'running_low')"
            class="py-1.5 rounded-lg text-[11px] font-semibold transition-all border"
            :class="
              item.status === 'running_low'
                ? 'bg-amber-500/25 text-amber-300 border-amber-500'
                : 'bg-slate-950 text-slate-400 border-slate-800 hover:bg-slate-800'
            "
          >
            {{ t('pantry.statusBtns.running_low') }}
          </button>
          <button
            type="button"
            @click="setStatus(item, 'out_of_stock')"
            class="py-1.5 rounded-lg text-[11px] font-semibold transition-all border"
            :class="
              item.status === 'out_of_stock'
                ? 'bg-rose-500/25 text-rose-300 border-rose-500'
                : 'bg-slate-950 text-slate-400 border-slate-800 hover:bg-slate-800'
            "
          >
            {{ t('pantry.statusBtns.out_of_stock') }}
          </button>
        </div>
      </div>
    </div>

    <!-- Add / Edit Ingredient Modal -->
    <BaseModal
      :is-open="isModalOpen"
      :title="editingIngredientId ? t('pantry.editIngredient') : t('pantry.newIngredient')"
      @close="isModalOpen = false"
    >
      <div class="space-y-4">
        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('pantry.ingredientName') }}
          </label>
          <input
            v-model="form.name"
            type="text"
            :placeholder="t('pantry.ingredientNamePlaceholder')"
            @keyup.enter="saveIngredient"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          />
        </div>

        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('pantry.ingredientCategory') }}
          </label>
          <select
            v-model="form.category"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          >
            <option v-for="cat in GROCERY_CATEGORIES" :key="cat.value" :value="cat.value">
              {{ t(`grocery.categories.${cat.key}`) }}
            </option>
          </select>
        </div>

        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('pantry.defaultStore') }}
          </label>
          <select
            v-model="form.default_store_id"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          >
            <option :value="null">{{ t('pantry.noDefaultStore') }}</option>
            <option v-for="store in catalog.stores" :key="store.id" :value="store.id">
              {{ store.name }}
            </option>
          </select>
        </div>
      </div>

      <template #footer>
        <button
          type="button"
          @click="isModalOpen = false"
          class="px-4 py-2 rounded-xl text-xs font-medium text-slate-300 bg-slate-800 hover:bg-slate-700"
        >
          {{ t('common.cancel') }}
        </button>
        <button
          type="button"
          @click="saveIngredient"
          :disabled="isSaving"
          class="px-4 py-2 rounded-xl text-xs font-semibold bg-emerald-500 hover:bg-emerald-400 text-slate-950 disabled:opacity-50"
        >
          {{ t('common.save') }}
        </button>
      </template>
    </BaseModal>

    <!-- Bulk Add Pantry Modal -->
    <BulkAddPantryModal
      :is-open="isBulkModalOpen"
      :stores="catalog.stores"
      @close="isBulkModalOpen = false"
      @added="handleBulkAdded"
    />

    <!-- Delete Confirmation -->
    <ConfirmDialog
      :is-open="Boolean(confirmDeleteTarget)"
      :title="t('common.confirmDeleteTitle')"
      :message="t('pantry.deleteConfirm', { name: confirmDeleteTarget?.ingredient?.name || '' })"
      :confirm-label="t('common.delete')"
      danger
      @cancel="confirmDeleteTarget = null"
      @confirm="executeDelete"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { ListPlus, Package, Pencil, Plus, Search, Store as StoreIcon, Trash2 } from 'lucide-vue-next'
import type { InventoryItem } from '@/api/types'
import { api } from '@/api/client'
import BaseModal from '@/components/BaseModal.vue'
import BulkAddPantryModal from '@/components/BulkAddPantryModal.vue'
import ConfirmDialog from '@/components/ConfirmDialog.vue'
import { useToast } from '@/composables/useToast'
import { useCatalogStore } from '@/stores/catalogStore'
import { GROCERY_CATEGORIES, getCategoryLabel } from '@/utils/categories'

const { t } = useI18n()
const toast = useToast()
const catalog = useCatalogStore()

const inventory = ref<InventoryItem[]>([])
const search = ref('')
const statusFilter = ref('all')
const isLoading = ref(false)
const isSaving = ref(false)

const isModalOpen = ref(false)
const isBulkModalOpen = ref(false)
const editingIngredientId = ref<number | null>(null)
const form = ref<{ name: string; category: string; default_store_id: number | null }>({
  name: '',
  category: 'Dry Goods & Pantry',
  default_store_id: null,
})

const confirmDeleteTarget = ref<InventoryItem | null>(null)

onMounted(async () => {
  await loadData()
})

async function loadData() {
  isLoading.value = true
  try {
    const [inv] = await Promise.all([api.getInventory(), catalog.fetchStores()])
    inventory.value = inv
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  } finally {
    isLoading.value = false
  }
}

async function handleBulkAdded() {
  await catalog.fetchIngredients(true)
  await loadData()
}

const filteredInventory = computed(() => {
  const statusPriority: Record<string, number> = {
    out_of_stock: 1,
    running_low: 2,
    in_stock: 3,
  }

  return inventory.value
    .filter((item) => {
      const nameMatch =
        !search.value ||
        item.ingredient?.name.toLowerCase().includes(search.value.toLowerCase())
      const statusMatch = statusFilter.value === 'all' || item.status === statusFilter.value
      return nameMatch && statusMatch
    })
    .sort((a, b) => {
      const pA = statusPriority[a.status] || 99
      const pB = statusPriority[b.status] || 99
      if (pA !== pB) return pA - pB
      return (a.ingredient?.name || '').localeCompare(b.ingredient?.name || '')
    })
})

function statusBadgeClass(status: string) {
  switch (status) {
    case 'in_stock':
      return 'bg-emerald-500/10 text-emerald-300 border-emerald-500/30'
    case 'running_low':
      return 'bg-amber-500/10 text-amber-300 border-amber-500/30'
    case 'out_of_stock':
      return 'bg-rose-500/10 text-rose-300 border-rose-500/30'
    default:
      return 'bg-slate-800 text-slate-300 border-slate-700'
  }
}

async function setStatus(
  item: InventoryItem,
  newStatus: 'in_stock' | 'running_low' | 'out_of_stock',
) {
  const prevStatus = item.status
  item.status = newStatus
  try {
    await api.updateInventoryStatus(item.id, newStatus)
  } catch (err) {
    item.status = prevStatus
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

function openModal(item?: InventoryItem) {
  if (item?.ingredient) {
    editingIngredientId.value = item.ingredient.id
    const knownCategory = GROCERY_CATEGORIES.some((c) => c.value === item.ingredient?.category)
    form.value = {
      name: item.ingredient.name,
      category: knownCategory ? item.ingredient.category : 'Other',
      default_store_id: item.ingredient.default_store_id ?? null,
    }
  } else {
    editingIngredientId.value = null
    form.value = {
      name: '',
      category: 'Dry Goods & Pantry',
      default_store_id: null,
    }
  }
  isModalOpen.value = true
}

async function saveIngredient() {
  if (!form.value.name.trim()) {
    toast.error(t('pantry.ingredientNamePlaceholder'))
    return
  }
  isSaving.value = true
  try {
    const payload = {
      name: form.value.name.trim(),
      category: form.value.category,
      default_store_id: form.value.default_store_id,
    }
    if (editingIngredientId.value) {
      await api.updateIngredient(editingIngredientId.value, payload)
    } else {
      await api.createIngredient(payload)
    }
    toast.success(t('pantry.ingredientSaved'))
    isModalOpen.value = false
    await Promise.all([loadData(), catalog.fetchIngredients(true)])
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  } finally {
    isSaving.value = false
  }
}

async function executeDelete() {
  const target = confirmDeleteTarget.value
  if (!target) return
  confirmDeleteTarget.value = null
  try {
    await api.deleteIngredient(target.ingredient_id)
    toast.success(t('pantry.ingredientDeleted'))
    await Promise.all([loadData(), catalog.fetchIngredients(true)])
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}
</script>
