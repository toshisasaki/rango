<template>
  <div class="p-4 sm:p-6 space-y-6">
    <!-- Header -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-bold text-slate-100 flex items-center gap-2">
          <span>🛒</span> {{ t('grocery.title') }}
        </h1>
        <p class="text-slate-400 text-sm">{{ t('grocery.subtitle') }}</p>
      </div>

      <div class="flex items-center gap-2">
        <button
          @click="generateFromPlan"
          :disabled="isGenerating"
          class="flex items-center gap-2 px-4 py-2.5 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold text-sm rounded-xl shadow-lg shadow-emerald-500/20 transition-all disabled:opacity-50"
        >
          <span>⚡</span> {{ isGenerating ? t('grocery.generating') : t('grocery.generateFromPlan') }}
        </button>
        <button
          @click="clearChecked"
          class="px-3 py-2.5 bg-slate-900 hover:bg-slate-800 text-slate-300 font-semibold text-xs border border-slate-800 rounded-xl"
        >
          {{ t('grocery.clearChecked') }}
        </button>
      </div>
    </div>

    <!-- Store Selector Tabs -->
    <div class="flex items-center gap-2 overflow-x-auto pb-1 border-b border-slate-800">
      <button
        @click="activeStoreId = null"
        class="px-4 py-2 rounded-xl text-xs font-bold transition-all border flex items-center gap-2"
        :class="activeStoreId === null ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40' : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-slate-200'"
      >
        <span>🏬</span> {{ t('grocery.allStores') }}
      </button>
      <button
        v-for="store in stores"
        :key="store.id"
        @click="activeStoreId = store.id"
        class="px-4 py-2 rounded-xl text-xs font-bold transition-all border flex items-center gap-2 whitespace-nowrap"
        :class="activeStoreId === store.id ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40' : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-slate-200'"
      >
        <span>{{ store.icon }}</span>
        <span>{{ store.name }}</span>
        <span v-if="store.is_default" class="text-[10px] bg-slate-800 text-emerald-400 px-1.5 py-0.5 rounded">{{ t('grocery.defaultBadge') }}</span>
      </button>
      <button @click="createNewStore" class="p-2 text-slate-400 hover:text-emerald-400 text-xs font-bold">
        {{ t('grocery.addStore') }}
      </button>
    </div>

    <!-- Quick Add Input Bar -->
    <div class="bg-slate-900 border border-slate-800 rounded-2xl p-3 flex flex-col sm:flex-row gap-2 shadow-lg">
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
        <option value="Produce">{{ t('grocery.categories.produce') }}</option>
        <option value="Dairy & Chilled">{{ t('grocery.categories.dairy') }}</option>
        <option value="Meat & Seafood">{{ t('grocery.categories.meat') }}</option>
        <option value="Bakery">{{ t('grocery.categories.bakery') }}</option>
        <option value="Dry Goods & Pantry">{{ t('grocery.categories.pantry') }}</option>
        <option value="Frozen">{{ t('grocery.categories.frozen') }}</option>
        <option value="Household & Hygiene">{{ t('grocery.categories.household') }}</option>
        <option value="Other">{{ t('grocery.categories.other') }}</option>
      </select>

      <button
        @click="quickAdd"
        class="px-5 py-2 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-bold text-xs rounded-xl shadow-md"
      >
        {{ t('grocery.addItem') }}
      </button>
    </div>

    <!-- Store Staples Drawer Button & Drawer Panel -->
    <div class="bg-slate-900/60 border border-slate-800/80 rounded-2xl p-4 space-y-3">
      <div class="flex items-center justify-between">
        <h3 class="text-xs font-bold uppercase tracking-wider text-slate-400 flex items-center gap-2">
          <span>⭐️</span> {{ t('grocery.staplesDrawerTitle') }}
        </h3>
        <button @click="showStaplesDrawer = !showStaplesDrawer" class="text-xs text-emerald-400 font-semibold hover:underline">
          {{ showStaplesDrawer ? t('grocery.hideDrawer') : t('grocery.showStaples') }}
        </button>
      </div>

      <div v-if="showStaplesDrawer" class="pt-2 border-t border-slate-800 space-y-3">
        <div v-if="activeStaples.length === 0" class="text-xs text-slate-500">
          {{ t('grocery.noStaples') }}
        </div>
        <div class="flex flex-wrap gap-2">
          <button
            v-for="staple in activeStaples"
            :key="staple.id"
            @click="addStapleToGrocery(staple)"
            class="px-3 py-1.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium border border-slate-700 flex items-center gap-1.5 group"
          >
            <span>+</span>
            <span>{{ staple.item_name }}</span>
            <span class="text-[10px] text-slate-400 group-hover:text-slate-200">({{ staple.category }})</span>
          </button>
        </div>

        <!-- Add new staple inline -->
        <div class="flex gap-2 pt-2 border-t border-slate-800/60">
          <input
            v-model="newStapleName"
            type="text"
            :placeholder="t('grocery.newStaplePlaceholder')"
            class="px-3 py-1.5 rounded-xl bg-slate-950 border border-slate-800 text-xs text-slate-100"
          />
          <button @click="createNewStaple" class="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-xs font-semibold rounded-xl text-slate-200">
            {{ t('grocery.saveStaple') }}
          </button>
        </div>
      </div>
    </div>

    <!-- Grouped Shopping List -->
    <div v-if="Object.keys(groupedItems).length === 0" class="text-center py-12 bg-slate-900/40 rounded-2xl border border-slate-800">
      <span class="text-4xl">🛒</span>
      <p class="text-slate-400 text-sm mt-2">{{ t('grocery.emptyList') }}</p>
    </div>

    <div v-else class="space-y-6">
      <div
        v-for="(items, category) in groupedItems"
        :key="category"
        class="bg-slate-900 border border-slate-800 rounded-2xl p-4 space-y-2 shadow-sm"
      >
        <h3 class="text-xs font-bold uppercase tracking-wider text-emerald-400 border-b border-slate-800 pb-2">
          {{ category }} ({{ items.length }})
        </h3>

        <div class="divide-y divide-slate-800/50">
          <div
            v-for="item in items"
            :key="item.id"
            class="py-2.5 flex items-center justify-between group"
          >
            <div class="flex items-center gap-3 cursor-pointer" @click="toggleCheck(item)">
              <input
                type="checkbox"
                :checked="item.is_checked"
                class="w-5 h-5 rounded accent-emerald-500 cursor-pointer"
              />
              <span
                class="text-sm font-medium transition-all"
                :class="item.is_checked ? 'line-through text-slate-500' : 'text-slate-100'"
              >
                {{ item.item_name }}
              </span>
              <span v-if="item.store && activeStoreId === null" class="text-[11px] px-2 py-0.5 rounded bg-slate-800 text-slate-400">
                {{ item.store.name }}
              </span>
              <span v-if="item.source === 'recipe'" class="text-[10px] px-1.5 py-0.5 rounded bg-amber-500/10 text-amber-300">
                {{ t('grocery.recipeSource') }}
              </span>
            </div>

            <button @click="deleteItem(item.id)" class="text-slate-500 hover:text-rose-400 text-sm p-1 opacity-0 group-hover:opacity-100 transition-opacity">
              ✕
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import type { Store, GroceryItem, StoreStaple } from '@/api/types'
import { api } from '@/api/client'

const { t } = useI18n()

const stores = ref<Store[]>([])
const groceryItems = ref<GroceryItem[]>([])
const staples = ref<StoreStaple[]>([])

const activeStoreId = ref<number | null>(null)
const quickAddText = ref('')
const quickAddCategory = ref('Produce')

const showStaplesDrawer = ref(false)
const newStapleName = ref('')

const isGenerating = ref(false)

onMounted(async () => {
  await loadData()
})

async function loadData() {
  const [sList, gList, stList] = await Promise.all([
    api.getStores(),
    api.getGroceryItems(),
    api.getStaples(),
  ])
  stores.value = sList
  groceryItems.value = gList
  staples.value = stList

  if (sList.length === 0) {
    const defaultStore = await api.createStore({ name: 'Supermercado', icon: '🏬', is_default: true })
    stores.value = [defaultStore]
  }
}

const activeStaples = computed(() => {
  if (activeStoreId.value === null) return staples.value
  return staples.value.filter(s => s.store_id === activeStoreId.value)
})

const groupedItems = computed(() => {
  const filtered = groceryItems.value.filter(i => {
    if (activeStoreId.value === null) return true
    return i.store_id === activeStoreId.value
  })

  const groups: Record<string, GroceryItem[]> = {}
  for (const item of filtered) {
    const cat = item.category || 'Outros'
    if (!groups[cat]) groups[cat] = []
    groups[cat].push(item)
  }
  return groups
})

async function createNewStore() {
  const name = prompt(t('grocery.enterStoreName'))
  if (name && name.trim()) {
    await api.createStore({ name: name.trim(), icon: '🏬' })
    await loadData()
  }
}

async function quickAdd() {
  if (!quickAddText.value.trim()) return

  const targetStoreId = activeStoreId.value || stores.value.find(s => s.is_default)?.id || stores.value[0]?.id || 1

  await api.addGroceryItem({
    store_id: targetStoreId,
    item_name: quickAddText.value.trim(),
    category: quickAddCategory.value,
    source: 'manual',
  })

  quickAddText.value = ''
  await loadData()
}

async function toggleCheck(item: GroceryItem) {
  await api.updateGroceryItem(item.id, { is_checked: !item.is_checked })
  await loadData()
}

async function deleteItem(id: number) {
  await api.deleteGroceryItem(id)
  await loadData()
}

async function clearChecked() {
  await api.clearCheckedGrocery()
  await loadData()
}

async function addStapleToGrocery(staple: StoreStaple) {
  await api.addGroceryItem({
    store_id: staple.store_id,
    item_name: staple.item_name,
    category: staple.category,
    source: 'staple',
  })
  await loadData()
}

async function createNewStaple() {
  if (!newStapleName.value.trim()) return
  const targetStoreId = activeStoreId.value || stores.value[0]?.id || 1

  await api.createStaple({
    store_id: targetStoreId,
    item_name: newStapleName.value.trim(),
    category: quickAddCategory.value,
  })

  newStapleName.value = ''
  await loadData()
}

async function generateFromPlan() {
  isGenerating.value = true
  try {
    const today = new Date()
    const startStr = today.toISOString().split('T')[0]
    const nextWeek = new Date(today)
    nextWeek.setDate(nextWeek.getDate() + 7)
    const endStr = nextWeek.toISOString().split('T')[0]

    await api.generateGroceryList(startStr, endStr)
    await loadData()
  } catch (err) {
    alert(err instanceof Error ? err.message : 'Failed to generate grocery list')
  } finally {
    isGenerating.value = false
  }
}
</script>
