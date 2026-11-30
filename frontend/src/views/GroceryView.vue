<template>
  <div class="p-4 sm:p-6 space-y-6">
    <!-- Offline Banner -->
    <div
      v-if="!isOnline || pendingCount > 0"
      class="flex flex-wrap items-center justify-between gap-2 px-4 py-3 rounded-xl border text-xs"
      :class="
        !isOnline
          ? 'bg-amber-500/10 border-amber-500/30 text-amber-200'
          : 'bg-sky-500/10 border-sky-500/30 text-sky-200'
      "
    >
      <div class="flex items-center gap-2">
        <WifiOff v-if="!isOnline" class="w-4 h-4 shrink-0" />
        <RefreshCw v-else class="w-4 h-4 shrink-0" :class="isSyncing ? 'animate-spin' : ''" />
        <span v-if="!isOnline">{{ t('grocery.offlineBanner') }}</span>
        <span v-else>{{ t('common.pendingSync', { count: pendingCount }) }}</span>
      </div>
      <button
        v-if="isOnline && pendingCount > 0"
        type="button"
        @click="triggerSync"
        :disabled="isSyncing"
        class="px-3 py-1 rounded-lg bg-sky-500/20 hover:bg-sky-500/30 font-semibold"
      >
        {{ isSyncing ? t('common.syncing') : t('common.syncNow') }}
      </button>
    </div>

    <!-- Header -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-bold text-slate-100 flex items-center gap-2.5">
          <ShoppingCart class="w-6 h-6 text-emerald-400" />
          <span>{{ t('grocery.title') }}</span>
        </h1>
        <p class="text-slate-400 text-sm mt-0.5">{{ t('grocery.subtitle') }}</p>
      </div>

      <div class="flex flex-wrap items-center gap-2">
        <button
          type="button"
          @click="openGenerateModal"
          :disabled="isGenerating || !isOnline"
          class="flex items-center gap-2 px-4 py-2.5 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold text-sm rounded-xl shadow-lg shadow-emerald-500/20 transition-all disabled:opacity-50"
        >
          <Sparkles class="w-4 h-4" />
          <span>{{ isGenerating ? t('grocery.generating') : t('grocery.generateFromPlan') }}</span>
        </button>
        <button
          type="button"
          @click="isClearDialogOpen = true"
          :disabled="checkedCount === 0"
          class="flex items-center gap-1.5 px-3 py-2.5 bg-slate-900 hover:bg-slate-800 text-slate-300 font-semibold text-xs border border-slate-800 rounded-xl disabled:opacity-40"
        >
          <CheckCheck class="w-4 h-4" />
          <span>{{ t('grocery.clearChecked') }}</span>
          <span v-if="checkedCount > 0" class="px-1.5 py-0.5 rounded bg-slate-800 text-emerald-400">
            {{ checkedCount }}
          </span>
        </button>
      </div>
    </div>

    <!-- Empty Stores Onboarding CTA -->
    <div
      v-if="!isLoading && stores.length === 0"
      class="text-center py-8 px-4 bg-slate-900/60 rounded-2xl border border-slate-800 space-y-3"
    >
      <StoreIcon class="w-9 h-9 text-slate-500 mx-auto" />
      <p class="text-sm text-slate-300 font-medium">{{ t('grocery.noStoresTitle') }}</p>
      <div class="flex justify-center gap-2">
        <button
          type="button"
          @click="createDefaultStore"
          class="px-4 py-2 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold text-xs"
        >
          {{ t('grocery.createDefaultStoreCta') }}
        </button>
        <button
          type="button"
          @click="openStoreModal()"
          class="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 font-semibold text-xs"
        >
          {{ t('grocery.addStore') }}
        </button>
      </div>
    </div>

    <!-- Store Selector Tabs -->
    <div v-else class="flex items-center gap-2 overflow-x-auto pb-2 border-b border-slate-800">
      <button
        type="button"
        @click="activeStoreId = null"
        class="px-3.5 py-2 rounded-xl text-xs font-bold transition-all border flex items-center gap-2 whitespace-nowrap"
        :class="
          activeStoreId === null
            ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40'
            : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-slate-200'
        "
      >
        <StoreIcon class="w-3.5 h-3.5" />
        <span>{{ t('grocery.allStores') }}</span>
      </button>

      <div
        v-for="store in stores"
        :key="store.id"
        class="flex items-center rounded-xl border transition-all whitespace-nowrap"
        :class="
          activeStoreId === store.id
            ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40'
            : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-slate-200'
        "
      >
        <button
          type="button"
          @click="activeStoreId = store.id"
          class="px-3 py-2 text-xs font-bold flex items-center gap-1.5"
        >
          <span>{{ store.icon }}</span>
          <span>{{ store.name }}</span>
          <span v-if="store.is_default" class="text-[10px] bg-slate-800 text-emerald-400 px-1.5 py-0.5 rounded">
            {{ t('grocery.defaultBadge') }}
          </span>
        </button>
        <button
          type="button"
          @click="openStoreModal(store)"
          class="pr-2.5 pl-1 py-2 text-slate-400 hover:text-slate-100"
          :aria-label="t('grocery.editStoreTitle')"
          :title="t('grocery.editStoreTitle')"
        >
          <Settings2 class="w-3.5 h-3.5" />
        </button>
      </div>

      <button
        type="button"
        @click="openStoreModal()"
        class="px-3 py-2 rounded-xl text-xs font-bold text-slate-400 hover:text-emerald-400 bg-slate-900/50 border border-dashed border-slate-700 hover:border-emerald-500/50 flex items-center gap-1 whitespace-nowrap"
      >
        <Plus class="w-3.5 h-3.5" />
        <span>{{ t('grocery.addStore') }}</span>
      </button>
    </div>

    <!-- Quick Add Input Bar -->
    <div v-if="stores.length > 0" class="bg-slate-900 border border-slate-800 rounded-2xl p-3 flex flex-col sm:flex-row gap-2 shadow-lg">
      <input
        v-model="quickAddText"
        @keyup.enter="quickAdd"
        type="text"
        :placeholder="t('grocery.quickAddPlaceholder')"
        class="flex-1 px-4 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-emerald-500"
      />

      <select
        v-model="quickAddCategory"
        class="px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-xs text-slate-300 focus:outline-none focus:border-emerald-500"
      >
        <option v-for="cat in GROCERY_CATEGORIES" :key="cat.value" :value="cat.value">
          {{ t(`grocery.categories.${cat.key}`) }}
        </option>
      </select>

      <button
        type="button"
        @click="quickAdd"
        class="px-5 py-2 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-bold text-xs rounded-xl shadow-md flex items-center justify-center gap-1.5"
      >
        <Plus class="w-4 h-4" />
        <span>{{ t('grocery.addItem') }}</span>
      </button>
    </div>

    <!-- Store Staples Drawer -->
    <div v-if="stores.length > 0" class="bg-slate-900/60 border border-slate-800/80 rounded-2xl p-4 space-y-3">
      <div class="flex items-center justify-between">
        <h3 class="text-xs font-bold uppercase tracking-wider text-slate-400 flex items-center gap-2">
          <Star class="w-3.5 h-3.5 text-amber-400" />
          <span>{{ t('grocery.staplesDrawerTitle') }}</span>
        </h3>
        <button
          type="button"
          @click="showStaplesDrawer = !showStaplesDrawer"
          class="text-xs text-emerald-400 font-semibold hover:underline flex items-center gap-1"
        >
          <span>{{ showStaplesDrawer ? t('grocery.hideDrawer') : t('grocery.showStaples') }}</span>
          <ChevronUp v-if="showStaplesDrawer" class="w-3.5 h-3.5" />
          <ChevronDown v-else class="w-3.5 h-3.5" />
        </button>
      </div>

      <div v-if="showStaplesDrawer" class="pt-2 border-t border-slate-800 space-y-3">
        <div v-if="activeStaples.length === 0" class="text-xs text-slate-500">
          {{ t('grocery.noStaples') }}
        </div>
        <div class="flex flex-wrap gap-2">
          <div
            v-for="staple in activeStaples"
            :key="staple.id"
            class="inline-flex items-center rounded-xl bg-slate-800 border border-slate-700 overflow-hidden"
          >
            <button
              type="button"
              @click="addStapleToGrocery(staple)"
              class="px-3 py-1.5 hover:bg-slate-700 text-slate-200 text-xs font-medium flex items-center gap-1.5"
            >
              <Plus class="w-3 h-3 text-emerald-400" />
              <span>{{ staple.item_name }}</span>
              <span class="text-[10px] text-slate-400">({{ getCategoryLabel(staple.category, t) }})</span>
            </button>
            <button
              type="button"
              @click="deleteStaple(staple)"
              class="px-2 py-1.5 text-slate-400 hover:text-rose-400 hover:bg-slate-700 border-l border-slate-700"
              :aria-label="t('common.delete')"
            >
              <X class="w-3 h-3" />
            </button>
          </div>
        </div>

        <!-- Add new staple inline -->
        <div class="flex flex-wrap gap-2 pt-2 border-t border-slate-800/60">
          <input
            v-model="newStapleName"
            @keyup.enter="createNewStaple"
            type="text"
            :placeholder="t('grocery.newStaplePlaceholder')"
            class="flex-1 min-w-[180px] px-3 py-1.5 rounded-xl bg-slate-950 border border-slate-800 text-xs text-slate-100 focus:outline-none focus:border-emerald-500"
          />
          <button
            type="button"
            @click="createNewStaple"
            class="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-xs font-semibold rounded-xl text-slate-200"
          >
            {{ t('grocery.saveStaple') }}
          </button>
        </div>
      </div>
    </div>

    <!-- Grouped Shopping List -->
    <div v-if="isLoading" class="text-center py-12 text-slate-400 text-sm">
      {{ t('common.loading') }}
    </div>

    <div
      v-else-if="Object.keys(groupedItems).length === 0"
      class="text-center py-12 bg-slate-900/40 rounded-2xl border border-slate-800 space-y-2"
    >
      <ShoppingCart class="w-10 h-10 text-slate-600 mx-auto" />
      <p class="text-slate-400 text-sm">{{ t('grocery.emptyList') }}</p>
    </div>

    <div v-else class="space-y-4">
      <div
        v-for="(items, categoryLabel) in groupedItems"
        :key="categoryLabel"
        class="bg-slate-900 border border-slate-800 rounded-2xl p-4 space-y-2 shadow-sm"
      >
        <h3 class="text-xs font-bold uppercase tracking-wider text-emerald-400 border-b border-slate-800 pb-2">
          {{ categoryLabel }} ({{ items.length }})
        </h3>

        <div class="divide-y divide-slate-800/50">
          <div
            v-for="item in items"
            :key="item.id"
            class="py-2.5 flex items-center justify-between gap-2 group"
          >
            <label class="flex items-center gap-3 cursor-pointer flex-1 min-w-0">
              <input
                type="checkbox"
                :checked="item.is_checked"
                @change="toggleCheck(item)"
                class="w-5 h-5 rounded accent-emerald-500 cursor-pointer shrink-0"
              />
              <span
                class="text-sm font-medium transition-all truncate"
                :class="item.is_checked ? 'line-through text-slate-500' : 'text-slate-100'"
              >
                {{ item.item_name }}
              </span>
              <span
                v-if="item.store && activeStoreId === null"
                class="text-[11px] px-2 py-0.5 rounded bg-slate-800 text-slate-400 shrink-0"
              >
                {{ item.store.name }}
              </span>
              <span
                v-if="item.source === 'recipe'"
                class="text-[10px] px-1.5 py-0.5 rounded bg-amber-500/10 text-amber-300 shrink-0"
              >
                {{ t('grocery.recipeSource') }}
              </span>
            </label>

            <button
              type="button"
              @click="deleteItem(item)"
              class="text-slate-400 hover:text-rose-400 p-1.5 rounded-lg hover:bg-slate-800 sm:opacity-0 sm:group-hover:opacity-100 focus:opacity-100 transition-opacity"
              :aria-label="t('common.delete')"
            >
              <Trash2 class="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Generate from Plan Modal -->
    <BaseModal
      :is-open="isGenerateModalOpen"
      :title="t('grocery.generateModalTitle')"
      size="sm"
      @close="isGenerateModalOpen = false"
    >
      <div class="space-y-3">
        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('grocery.generateStartDate') }}
          </label>
          <input
            v-model="generateStartDate"
            type="date"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          />
        </div>
        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('grocery.generateEndDate') }}
          </label>
          <input
            v-model="generateEndDate"
            type="date"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          />
        </div>
      </div>

      <template #footer>
        <button
          type="button"
          @click="isGenerateModalOpen = false"
          class="px-4 py-2 rounded-xl text-xs font-medium text-slate-300 bg-slate-800 hover:bg-slate-700"
        >
          {{ t('common.cancel') }}
        </button>
        <button
          type="button"
          @click="generateFromPlan"
          :disabled="isGenerating"
          class="px-4 py-2 rounded-xl text-xs font-semibold bg-emerald-500 hover:bg-emerald-400 text-slate-950 disabled:opacity-50"
        >
          {{ isGenerating ? t('grocery.generating') : t('grocery.generateAction') }}
        </button>
      </template>
    </BaseModal>

    <!-- Create / Edit Store Modal -->
    <BaseModal
      :is-open="isStoreModalOpen"
      :title="editingStoreId ? t('grocery.editStoreTitle') : t('grocery.createStoreTitle')"
      size="sm"
      @close="isStoreModalOpen = false"
    >
      <div class="space-y-3">
        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('grocery.storeNameLabel') }}
          </label>
          <input
            v-model="storeForm.name"
            type="text"
            :placeholder="t('grocery.storeNamePlaceholder')"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          />
        </div>
        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('grocery.storeIconLabel') }}
          </label>
          <input
            v-model="storeForm.icon"
            type="text"
            maxlength="4"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          />
        </div>
        <label class="flex items-center gap-2.5 text-xs text-slate-300 cursor-pointer pt-1">
          <input
            v-model="storeForm.is_default"
            type="checkbox"
            class="w-4 h-4 rounded accent-emerald-500"
          />
          <span>{{ t('grocery.storeDefaultLabel') }}</span>
        </label>
      </div>

      <template #footer>
        <button
          v-if="editingStoreId"
          type="button"
          @click="promptDeleteStore"
          class="mr-auto px-3 py-2 rounded-xl text-xs font-semibold text-rose-400 hover:bg-rose-500/10"
        >
          {{ t('common.delete') }}
        </button>
        <button
          type="button"
          @click="isStoreModalOpen = false"
          class="px-4 py-2 rounded-xl text-xs font-medium text-slate-300 bg-slate-800 hover:bg-slate-700"
        >
          {{ t('common.cancel') }}
        </button>
        <button
          type="button"
          @click="saveStore"
          class="px-4 py-2 rounded-xl text-xs font-semibold bg-emerald-500 hover:bg-emerald-400 text-slate-950"
        >
          {{ t('common.save') }}
        </button>
      </template>
    </BaseModal>

    <!-- Clear Checked Confirmation with Restock Option -->
    <ConfirmDialog
      :is-open="isClearDialogOpen"
      :title="t('grocery.clearCheckedTitle')"
      :message="t('grocery.clearCheckedConfirm')"
      :confirm-label="t('grocery.clearChecked')"
      :checkbox-label="t('grocery.restockPantryOption')"
      v-model:checkbox-value="restockOnClear"
      @cancel="isClearDialogOpen = false"
      @confirm="clearChecked"
    />

    <!-- Delete Store Confirmation -->
    <ConfirmDialog
      :is-open="Boolean(storeToDelete)"
      :title="t('common.confirmDeleteTitle')"
      :message="t('grocery.deleteStoreConfirm', { name: storeToDelete?.name || '' })"
      :confirm-label="t('common.delete')"
      danger
      @cancel="storeToDelete = null"
      @confirm="executeDeleteStore"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useI18n } from 'vue-i18n'
import {
  CheckCheck,
  ChevronDown,
  ChevronUp,
  Plus,
  RefreshCw,
  Settings2,
  ShoppingCart,
  Sparkles,
  Star,
  Store as StoreIcon,
  Trash2,
  WifiOff,
  X,
} from 'lucide-vue-next'
import type { Store, GroceryItem, StoreStaple } from '@/api/types'
import { api } from '@/api/client'
import BaseModal from '@/components/BaseModal.vue'
import ConfirmDialog from '@/components/ConfirmDialog.vue'
import { useOfflineSync } from '@/composables/useOfflineSync'
import { useToast } from '@/composables/useToast'
import { useCatalogStore } from '@/stores/catalogStore'
import { GROCERY_CATEGORIES, getCategoryLabel } from '@/utils/categories'
import { addDays, formatLocalDate } from '@/utils/date'

const { t } = useI18n()
const toast = useToast()
const catalog = useCatalogStore()

const stores = ref<Store[]>([])
const groceryItems = ref<GroceryItem[]>([])
const staples = ref<StoreStaple[]>([])

const activeStoreId = ref<number | null>(null)
const quickAddText = ref('')
const quickAddCategory = ref('Produce')

const showStaplesDrawer = ref(false)
const newStapleName = ref('')

const isLoading = ref(false)
const isGenerating = ref(false)
const isGenerateModalOpen = ref(false)
const generateStartDate = ref(formatLocalDate(new Date()))
const generateEndDate = ref(formatLocalDate(addDays(new Date(), 6)))

const isClearDialogOpen = ref(false)
const restockOnClear = ref(true)

const isStoreModalOpen = ref(false)
const editingStoreId = ref<number | null>(null)
const storeForm = ref({ name: '', icon: '🛒', is_default: false })
const storeToDelete = ref<Store | null>(null)

let tempItemCounter = -1

const {
  isOnline,
  pendingCount,
  isSyncing,
  cacheGrocerySnapshot,
  getCachedGrocerySnapshot,
  enqueueOfflineMutation,
  syncPendingMutations,
  unregisterCallback,
} = useOfflineSync(() => {
  void loadData()
})

onMounted(async () => {
  await loadData()
})

onUnmounted(() => {
  unregisterCallback()
})

async function persistSnapshot() {
  await cacheGrocerySnapshot({
    items: groceryItems.value,
    stores: stores.value,
    staples: staples.value,
  })
}

async function loadData() {
  isLoading.value = true
  try {
    if (isOnline.value) {
      if (pendingCount.value > 0) {
        const res = await syncPendingMutations()
        if (res.synced > 0) {
          toast.success(t('grocery.syncedToast', { count: res.synced }))
        }
      }
      const [sList, gList, stList] = await Promise.all([
        api.getStores(),
        api.getGroceryItems(),
        api.getStaples(),
      ])
      stores.value = sList
      groceryItems.value = gList
      staples.value = stList
      catalog.stores = sList
      await persistSnapshot()
      return
    }
  } catch (err) {
    // Fall through to IndexedDB snapshot if offline or unreachable
    if (isOnline.value) {
      toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
    }
  } finally {
    isLoading.value = false
  }

  const cached = await getCachedGrocerySnapshot()
  if (cached) {
    stores.value = cached.stores
    groceryItems.value = cached.items
    staples.value = cached.staples
  }
}

async function triggerSync() {
  const res = await syncPendingMutations()
  if (res.synced > 0) {
    toast.success(t('grocery.syncedToast', { count: res.synced }))
    await loadData()
  }
}

const activeStaples = computed(() => {
  if (activeStoreId.value === null) return staples.value
  return staples.value.filter((s) => s.store_id === activeStoreId.value)
})

const checkedCount = computed(() => groceryItems.value.filter((i) => i.is_checked).length)

const groupedItems = computed(() => {
  const filtered = groceryItems.value.filter((i) => {
    if (activeStoreId.value === null) return true
    return i.store_id === activeStoreId.value
  })

  const groups: Record<string, GroceryItem[]> = {}
  for (const item of filtered) {
    const label = getCategoryLabel(item.category, t)
    if (!groups[label]) groups[label] = []
    groups[label].push(item)
  }
  return groups
})

function resolveTargetStoreId(): number | null {
  return (
    activeStoreId.value ??
    stores.value.find((s) => s.is_default)?.id ??
    stores.value[0]?.id ??
    null
  )
}

async function createDefaultStore() {
  try {
    await api.createStore({ name: 'Supermarket', icon: '🛒', is_default: true })
    toast.success(t('grocery.storeSaved'))
    await loadData()
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

function openStoreModal(store?: Store) {
  if (store) {
    editingStoreId.value = store.id
    storeForm.value = { name: store.name, icon: store.icon || '🛒', is_default: store.is_default }
  } else {
    editingStoreId.value = null
    storeForm.value = { name: '', icon: '🛒', is_default: stores.value.length === 0 }
  }
  isStoreModalOpen.value = true
}

async function saveStore() {
  if (!storeForm.value.name.trim()) return
  try {
    const payload = {
      name: storeForm.value.name.trim(),
      icon: storeForm.value.icon.trim() || '🛒',
      is_default: storeForm.value.is_default,
    }
    if (editingStoreId.value) {
      await api.updateStore(editingStoreId.value, payload)
    } else {
      await api.createStore(payload)
    }
    toast.success(t('grocery.storeSaved'))
    isStoreModalOpen.value = false
    await loadData()
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

function promptDeleteStore() {
  const store = stores.value.find((s) => s.id === editingStoreId.value) || null
  isStoreModalOpen.value = false
  storeToDelete.value = store
}

async function executeDeleteStore() {
  const target = storeToDelete.value
  if (!target) return
  storeToDelete.value = null
  try {
    await api.deleteStore(target.id)
    if (activeStoreId.value === target.id) {
      activeStoreId.value = null
    }
    toast.success(t('grocery.storeDeleted'))
    await loadData()
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

async function quickAdd() {
  const name = quickAddText.value.trim()
  if (!name) return

  const targetStoreId = resolveTargetStoreId()
  if (targetStoreId === null) return

  const payload = {
    store_id: targetStoreId,
    item_name: name,
    category: quickAddCategory.value,
    source: 'manual' as const,
  }

  quickAddText.value = ''

  if (!isOnline.value) {
    const tempId = tempItemCounter--
    const store = stores.value.find((s) => s.id === targetStoreId) || null
    groceryItems.value.push({
      id: tempId,
      ...payload,
      is_checked: false,
      created_at: new Date().toISOString(),
      store,
    })
    await enqueueOfflineMutation({ type: 'add_item', tempId, payload })
    await persistSnapshot()
    return
  }

  try {
    const created = await api.addGroceryItem(payload)
    groceryItems.value.push(created)
    await persistSnapshot()
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

async function toggleCheck(item: GroceryItem) {
  const nextChecked = !item.is_checked
  item.is_checked = nextChecked

  if (!isOnline.value) {
    await enqueueOfflineMutation({ type: 'toggle_check', itemId: item.id, isChecked: nextChecked })
    await persistSnapshot()
    return
  }

  try {
    await api.updateGroceryItem(item.id, { is_checked: nextChecked })
    await persistSnapshot()
  } catch {
    // Queue for retry if network dropped mid-flight
    await enqueueOfflineMutation({ type: 'toggle_check', itemId: item.id, isChecked: nextChecked })
    await persistSnapshot()
  }
}

async function deleteItem(item: GroceryItem) {
  const prev = [...groceryItems.value]
  groceryItems.value = groceryItems.value.filter((i) => i.id !== item.id)

  if (!isOnline.value) {
    await enqueueOfflineMutation({ type: 'delete_item', itemId: item.id })
    await persistSnapshot()
    return
  }

  try {
    await api.deleteGroceryItem(item.id)
    await persistSnapshot()
  } catch (err) {
    groceryItems.value = prev
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

async function clearChecked() {
  isClearDialogOpen.value = false
  const restock = restockOnClear.value

  if (!isOnline.value) {
    groceryItems.value = groceryItems.value.filter((i) => !i.is_checked)
    await enqueueOfflineMutation({ type: 'clear_checked', restockPantry: restock })
    await persistSnapshot()
    toast.success(t('grocery.clearedSuccess'))
    return
  }

  try {
    await api.clearCheckedGrocery(restock)
    groceryItems.value = groceryItems.value.filter((i) => !i.is_checked)
    await persistSnapshot()
    toast.success(t('grocery.clearedSuccess'))
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

async function addStapleToGrocery(staple: StoreStaple) {
  const payload = {
    store_id: staple.store_id,
    item_name: staple.item_name,
    category: staple.category,
    source: 'staple' as const,
  }

  if (!isOnline.value) {
    const tempId = tempItemCounter--
    const store = stores.value.find((s) => s.id === staple.store_id) || null
    groceryItems.value.push({
      id: tempId,
      ...payload,
      is_checked: false,
      created_at: new Date().toISOString(),
      store,
    })
    await enqueueOfflineMutation({ type: 'add_item', tempId, payload })
    await persistSnapshot()
    toast.success(t('grocery.stapleAdded', { name: staple.item_name }))
    return
  }

  try {
    const created = await api.addGroceryItem(payload)
    groceryItems.value.push(created)
    await persistSnapshot()
    toast.success(t('grocery.stapleAdded', { name: staple.item_name }))
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

async function createNewStaple() {
  const name = newStapleName.value.trim()
  if (!name) return
  const targetStoreId = resolveTargetStoreId()
  if (targetStoreId === null) return

  try {
    const created = await api.createStaple({
      store_id: targetStoreId,
      item_name: name,
      category: quickAddCategory.value,
    })
    staples.value.push(created)
    newStapleName.value = ''
    await persistSnapshot()
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

async function deleteStaple(staple: StoreStaple) {
  try {
    await api.deleteStaple(staple.id)
    staples.value = staples.value.filter((s) => s.id !== staple.id)
    await persistSnapshot()
    toast.success(t('grocery.stapleDeleted'))
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

function openGenerateModal() {
  const today = new Date()
  generateStartDate.value = formatLocalDate(today)
  generateEndDate.value = formatLocalDate(addDays(today, 6))
  isGenerateModalOpen.value = true
}

async function generateFromPlan() {
  isGenerating.value = true
  try {
    const added = await api.generateGroceryList(generateStartDate.value, generateEndDate.value)
    isGenerateModalOpen.value = false
    if (added.length > 0) {
      toast.success(t('grocery.generatedSuccess', { count: added.length }))
    } else {
      toast.info(t('grocery.generatedNone'))
    }
    await loadData()
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  } finally {
    isGenerating.value = false
  }
}
</script>
