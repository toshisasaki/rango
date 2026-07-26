<template>
  <div class="p-4 sm:p-6 space-y-6">
    <!-- Header -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-bold text-slate-100 flex items-center gap-2">
          <span>🥫</span> {{ t('pantry.title') }}
        </h1>
        <p class="text-slate-400 text-sm">{{ t('pantry.subtitle') }}</p>
      </div>

      <div class="flex items-center gap-2">
        <button
          @click="openAddIngredientModal"
          class="flex items-center gap-2 px-4 py-2.5 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold text-sm rounded-xl shadow-lg shadow-emerald-500/20"
        >
          <span>➕</span> {{ t('pantry.newIngredient') }}
        </button>
      </div>
    </div>

    <!-- Search & Filter Bar -->
    <div class="flex flex-col sm:flex-row gap-3">
      <div class="relative flex-1">
        <span class="absolute left-3 top-2.5 text-slate-500">🔍</span>
        <input
          v-model="search"
          type="text"
          :placeholder="t('pantry.searchPlaceholder')"
          class="w-full pl-9 pr-4 py-2 rounded-xl bg-slate-900 border border-slate-800 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-emerald-500"
        />
      </div>

      <div class="flex items-center gap-2 overflow-x-auto">
        <button
          v-for="st in ['all', 'out_of_stock', 'running_low', 'in_stock']"
          :key="st"
          @click="statusFilter = st"
          class="px-3 py-1.5 rounded-lg text-xs font-semibold uppercase tracking-wider border transition-all whitespace-nowrap"
          :class="[
            statusFilter === st
              ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40'
              : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-slate-200'
          ]"
        >
          {{ t(`pantry.filters.${st}`) }}
        </button>
      </div>
    </div>

    <!-- Inventory Cards / Audit Checklist -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
      <div
        v-for="item in filteredInventory"
        :key="item.id"
        class="bg-slate-900 border border-slate-800 rounded-2xl p-4 flex flex-col justify-between space-y-3 shadow-sm hover:border-slate-700 transition-all"
      >
        <div class="flex items-start justify-between">
          <div>
            <h3 class="font-bold text-slate-100 text-base">{{ item.ingredient?.name }}</h3>
            <span class="text-xs text-slate-400">{{ item.ingredient?.category }}</span>
          </div>

          <div class="flex items-center gap-2">
            <!-- Status badge -->
            <span
              class="px-2.5 py-1 rounded-lg text-[11px] font-bold uppercase tracking-wider border"
              :class="statusBadgeClass(item.status)"
            >
              {{ t(`pantry.statusBtns.${item.status}`) }}
            </span>

            <!-- Delete ingredient button -->
            <button
              @click="deleteItem(item)"
              class="p-1 text-slate-400 hover:text-rose-400 text-xs transition-colors"
              title="Excluir da despensa"
            >
              🗑️
            </button>
          </div>
        </div>

        <!-- Rapid Toggle Status Button Row -->
        <div class="grid grid-cols-3 gap-1 pt-2 border-t border-slate-800">
          <button
            @click="setStatus(item, 'in_stock')"
            class="py-1.5 rounded-lg text-[11px] font-semibold transition-all border"
            :class="item.status === 'in_stock' ? 'bg-emerald-500/30 text-emerald-300 border-emerald-500' : 'bg-slate-950 text-slate-400 border-slate-800 hover:bg-slate-800'"
          >
            {{ t('pantry.statusBtns.in_stock') }}
          </button>
          <button
            @click="setStatus(item, 'running_low')"
            class="py-1.5 rounded-lg text-[11px] font-semibold transition-all border"
            :class="item.status === 'running_low' ? 'bg-amber-500/30 text-amber-300 border-amber-500' : 'bg-slate-950 text-slate-400 border-slate-800 hover:bg-slate-800'"
          >
            {{ t('pantry.statusBtns.running_low') }}
          </button>
          <button
            @click="setStatus(item, 'out_of_stock')"
            class="py-1.5 rounded-lg text-[11px] font-semibold transition-all border"
            :class="item.status === 'out_of_stock' ? 'bg-rose-500/30 text-rose-300 border-rose-500' : 'bg-slate-950 text-slate-400 border-slate-800 hover:bg-slate-800'"
          >
            {{ t('pantry.statusBtns.out_of_stock') }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import type { InventoryItem } from '@/api/types'
import { api } from '@/api/client'

const { t } = useI18n()

const inventory = ref<InventoryItem[]>([])
const search = ref('')
const statusFilter = ref('all')

onMounted(async () => {
  await loadData()
})

async function loadData() {
  inventory.value = await api.getInventory()
}

const filteredInventory = computed(() => {
  const statusPriority: Record<string, number> = {
    out_of_stock: 1,
    running_low: 2,
    in_stock: 3,
  }

  return inventory.value
    .filter(item => {
      const nameMatch = !search.value || item.ingredient?.name.toLowerCase().includes(search.value.toLowerCase())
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

async function setStatus(item: InventoryItem, newStatus: 'in_stock' | 'running_low' | 'out_of_stock') {
  item.status = newStatus
  await api.updateInventoryStatus(item.id, newStatus)
}

async function deleteItem(item: InventoryItem) {
  if (!item.ingredient) return
  if (confirm(t('pantry.deleteConfirm', { name: item.ingredient.name }))) {
    await api.deleteIngredient(item.ingredient_id)
    await loadData()
  }
}

async function openAddIngredientModal() {
  const name = prompt(t('pantry.newIngredientNamePrompt'))
  if (name && name.trim()) {
    const category = prompt(t('pantry.newIngredientCategoryPrompt'), 'Mercearia') || 'Mercearia'
    await api.createIngredient({ name: name.trim(), category })
    await loadData()
  }
}
</script>
