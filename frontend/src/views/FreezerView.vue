<template>
  <div class="p-4 sm:p-6 space-y-6">
    <!-- Header -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-bold text-slate-100 flex items-center gap-2">
          <span>🧊</span> Freezer Inventory
        </h1>
        <p class="text-slate-400 text-sm">Track pre-cooked meals, leftover portions, and frozen stock.</p>
      </div>

      <button
        @click="openAddModal"
        class="flex items-center gap-2 px-4 py-2.5 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold text-sm rounded-xl shadow-lg shadow-emerald-500/20"
      >
        <span>➕</span> Add Frozen Item
      </button>
    </div>

    <!-- Items List -->
    <div v-if="freezerItems.length === 0" class="text-center py-12 bg-slate-900/40 rounded-2xl border border-slate-800">
      <span class="text-4xl">🧊</span>
      <p class="text-slate-400 text-sm mt-2">No items in the freezer!</p>
    </div>

    <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      <div
        v-for="item in freezerItems"
        :key="item.id"
        class="bg-slate-900 border border-slate-800 rounded-2xl p-5 flex flex-col justify-between space-y-4 shadow-sm"
      >
        <div class="space-y-1">
          <div class="flex items-start justify-between">
            <h3 class="font-bold text-slate-100 text-lg">{{ item.name }}</h3>
            <button @click="deleteItem(item.id)" class="text-slate-500 hover:text-rose-400 text-xs p-1">🗑️</button>
          </div>
          <p class="text-xs text-slate-400">Date Frozen: {{ item.date_frozen }}</p>
        </div>

        <!-- Quantity Adjuster -->
        <div class="flex items-center justify-between pt-3 border-t border-slate-800">
          <span class="text-xs font-semibold uppercase tracking-wider text-slate-400">Portion Count</span>
          <div class="flex items-center gap-3 bg-slate-950 px-3 py-1.5 rounded-xl border border-slate-800">
            <button
              @click="updateQuantity(item, -1)"
              class="w-7 h-7 rounded-lg bg-slate-800 text-slate-300 font-bold hover:bg-slate-700 flex items-center justify-center text-sm"
            >
              -
            </button>
            <span class="font-bold text-emerald-400 text-base w-4 text-center">{{ item.quantity }}</span>
            <button
              @click="updateQuantity(item, 1)"
              class="w-7 h-7 rounded-lg bg-slate-800 text-slate-300 font-bold hover:bg-slate-700 flex items-center justify-center text-sm"
            >
              +
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import type { FreezerItem } from '@/api/types'
import { api } from '@/api/client'

const freezerItems = ref<FreezerItem[]>([])

onMounted(async () => {
  await loadData()
})

async function loadData() {
  freezerItems.value = await api.getFreezerItems()
}

async function updateQuantity(item: FreezerItem, delta: number) {
  const newQty = item.quantity + delta
  if (newQty <= 0) {
    if (confirm(`Remove ${item.name} from freezer inventory?`)) {
      await api.deleteFreezerItem(item.id)
      await loadData()
    }
  } else {
    item.quantity = newQty
    await api.updateFreezerItem(item.id, { quantity: newQty })
  }
}

async function deleteItem(id: number) {
  if (confirm('Delete this freezer item?')) {
    await api.deleteFreezerItem(id)
    await loadData()
  }
}

async function openAddModal() {
  const name = prompt('Enter freezer meal name:')
  if (name && name.trim()) {
    const qtyStr = prompt('Enter quantity of portions:', '2')
    const qty = parseInt(qtyStr || '1', 10) || 1
    await api.createFreezerItem({ name: name.trim(), quantity: qty })
    await loadData()
  }
}
</script>
