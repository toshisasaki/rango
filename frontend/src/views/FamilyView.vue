<template>
  <div class="p-4 sm:p-6 space-y-6">
    <!-- Header -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-bold text-slate-100 flex items-center gap-2">
          <span>👨‍👩‍👧‍👦</span> {{ t('family.title') }}
        </h1>
        <p class="text-slate-400 text-sm">{{ t('family.subtitle') }}</p>
      </div>

      <button
        @click="openModal()"
        class="flex items-center justify-center gap-2 px-4 py-2.5 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold text-sm rounded-xl shadow-lg shadow-emerald-500/20 transition-all self-start"
      >
        <span>➕</span> {{ t('family.addMember') }}
      </button>
    </div>

    <!-- Summary Stats Bar -->
    <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
      <div class="bg-slate-900 border border-slate-800 rounded-2xl p-4 flex items-center gap-4">
        <div class="w-12 h-12 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 flex items-center justify-center text-2xl">
          👥
        </div>
        <div>
          <span class="text-xs text-slate-400 font-medium uppercase tracking-wider">{{ t('family.totalMembers') }}</span>
          <h2 class="text-2xl font-bold text-slate-100">{{ members.length }}</h2>
        </div>
      </div>

      <div class="bg-slate-900 border border-slate-800 rounded-2xl p-4 flex items-center gap-4">
        <div class="w-12 h-12 rounded-xl bg-amber-500/10 border border-amber-500/20 text-amber-300 flex items-center justify-center text-2xl">
          🍽️
        </div>
        <div>
          <span class="text-xs text-slate-400 font-medium uppercase tracking-wider">{{ t('family.totalMealsPerDay') }}</span>
          <h2 class="text-2xl font-bold text-slate-100">{{ totalMealsPerDay }}</h2>
        </div>
      </div>

      <div class="bg-slate-900 border border-slate-800 rounded-2xl p-4 flex items-center gap-4">
        <div class="w-12 h-12 rounded-xl bg-teal-500/10 border border-teal-500/20 text-teal-300 flex items-center justify-center text-2xl">
          🍼
        </div>
        <div>
          <span class="text-xs text-slate-400 font-medium uppercase tracking-wider">Breakdown</span>
          <p class="text-xs text-slate-200 font-semibold mt-1">
            {{ adultCount }} {{ t('family.types.adult') }}s • {{ childCount }} {{ t('family.types.child') }}s • {{ babyCount }} {{ t('family.types.baby') }}s
          </p>
        </div>
      </div>
    </div>

    <!-- Family Member Cards -->
    <div v-if="members.length === 0" class="text-center py-12 bg-slate-900/40 rounded-2xl border border-slate-800">
      <span class="text-4xl">👶</span>
      <p class="text-slate-400 text-sm mt-2">{{ t('family.emptyState') }}</p>
    </div>

    <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      <div
        v-for="member in members"
        :key="member.id"
        class="bg-slate-900 border border-slate-800 rounded-2xl p-5 flex flex-col justify-between space-y-4 shadow-sm hover:border-slate-700 transition-all"
      >
        <div class="space-y-2">
          <div class="flex items-start justify-between">
            <div class="flex items-center gap-2">
              <span class="text-2xl">{{ typeIcon(member.member_type) }}</span>
              <div>
                <h3 class="font-bold text-slate-100 text-base">{{ member.name }}</h3>
                <span
                  class="px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider border inline-block mt-0.5"
                  :class="typeBadgeClass(member.member_type)"
                >
                  {{ t(`family.types.${member.member_type}`) }}
                </span>
              </div>
            </div>

            <div class="flex gap-1">
              <button @click="openModal(member)" class="p-1 text-slate-400 hover:text-slate-200 text-xs">✏️</button>
              <button @click="deleteMember(member.id, member.name)" class="p-1 text-slate-400 hover:text-rose-400 text-xs">🗑️</button>
            </div>
          </div>

          <p v-if="member.notes" class="text-xs text-slate-400 italic">
            "{{ member.notes }}"
          </p>
        </div>

        <!-- Meals per day counter badge -->
        <div class="pt-3 border-t border-slate-800 flex items-center justify-between">
          <span class="text-xs text-slate-400 font-medium">{{ t('family.mealsPerDay') }}</span>
          <div class="flex items-center gap-1.5 bg-slate-950 px-3 py-1 rounded-xl border border-slate-800">
            <span class="font-extrabold text-emerald-400 text-base">{{ member.daily_meals_count }}</span>
            <span class="text-xs text-slate-400">refeições</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Create/Edit Member Modal -->
    <div v-if="isModalOpen" class="fixed inset-0 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4 z-50">
      <div class="bg-slate-900 border border-slate-800 rounded-2xl p-6 max-w-md w-full shadow-2xl space-y-4">
        <div class="flex justify-between items-center border-b border-slate-800 pb-3">
          <h2 class="text-lg font-bold text-slate-100">{{ editingId ? t('family.editTitle') : t('family.createTitle') }}</h2>
          <button @click="isModalOpen = false" class="text-slate-400 hover:text-slate-200 text-xl font-bold">✕</button>
        </div>

        <div class="space-y-3">
          <div>
            <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">{{ t('family.name') }}</label>
            <input
              v-model="form.name"
              type="text"
              :placeholder="t('family.namePlaceholder')"
              class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
            />
          </div>

          <div>
            <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">{{ t('family.type') }}</label>
            <select
              v-model="form.member_type"
              @change="onTypeChange"
              class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
            >
              <option value="adult">🧑 {{ t('family.types.adult') }}</option>
              <option value="child">🧒 {{ t('family.types.child') }}</option>
              <option value="baby">👶 {{ t('family.types.baby') }}</option>
            </select>
          </div>

          <div>
            <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">{{ t('family.mealsPerDay') }}</label>
            <input
              v-model.number="form.daily_meals_count"
              type="number"
              min="1"
              max="10"
              class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
            />
          </div>

          <div>
            <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">{{ t('family.notes') }}</label>
            <input
              v-model="form.notes"
              type="text"
              placeholder="e.g. Formula, no dairy, pureed food"
              class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
            />
          </div>
        </div>

        <div class="flex justify-end gap-2 pt-2 border-t border-slate-800">
          <button @click="isModalOpen = false" class="px-4 py-2 rounded-xl text-xs font-medium text-slate-400 bg-slate-800/40">
            {{ t('planner.cancel') }}
          </button>
          <button @click="saveMember" class="px-4 py-2 rounded-xl text-xs font-semibold bg-emerald-500 hover:bg-emerald-400 text-slate-950 shadow-md">
            {{ t('family.saveMember') }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import type { FamilyMember } from '@/api/types'
import { api } from '@/api/client'

const { t } = useI18n()

const members = ref<FamilyMember[]>([])
const isModalOpen = ref(false)
const editingId = ref<number | null>(null)

const form = ref({
  name: '',
  member_type: 'adult' as 'adult' | 'child' | 'baby',
  daily_meals_count: 3,
  notes: '',
})

onMounted(async () => {
  await loadData()
})

async function loadData() {
  const list = await api.getFamilyMembers()
  members.value = list

  // Seed initial default family if empty (2 Adults, 1 Baby)
  if (list.length === 0) {
    await api.createFamilyMember({ name: 'Adulto 1', member_type: 'adult', daily_meals_count: 3 })
    await api.createFamilyMember({ name: 'Adulto 2', member_type: 'adult', daily_meals_count: 3 })
    await api.createFamilyMember({ name: 'Bebê', member_type: 'baby', daily_meals_count: 4, notes: 'Papinhas e leite' })
    members.value = await api.getFamilyMembers()
  }
}

const totalMealsPerDay = computed(() => {
  return members.value.reduce((sum, m) => sum + m.daily_meals_count, 0)
})

const adultCount = computed(() => members.value.filter(m => m.member_type === 'adult').length)
const childCount = computed(() => members.value.filter(m => m.member_type === 'child').length)
const babyCount = computed(() => members.value.filter(m => m.member_type === 'baby').length)

function typeIcon(type: string) {
  switch (type) {
    case 'adult': return '🧑'
    case 'child': return '🧒'
    case 'baby': return '👶'
    default: return '👤'
  }
}

function typeBadgeClass(type: string) {
  switch (type) {
    case 'adult': return 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30'
    case 'child': return 'bg-teal-500/20 text-teal-300 border-teal-500/30'
    case 'baby': return 'bg-amber-500/20 text-amber-300 border-amber-500/30'
    default: return 'bg-slate-800 text-slate-300'
  }
}

function onTypeChange() {
  if (form.value.member_type === 'baby' || form.value.member_type === 'child') {
    form.value.daily_meals_count = 4
  } else {
    form.value.daily_meals_count = 3
  }
}

function openModal(member?: FamilyMember) {
  if (member) {
    editingId.value = member.id
    form.value = {
      name: member.name,
      member_type: member.member_type,
      daily_meals_count: member.daily_meals_count,
      notes: member.notes || '',
    }
  } else {
    editingId.value = null
    form.value = {
      name: '',
      member_type: 'adult',
      daily_meals_count: 3,
      notes: '',
    }
  }
  isModalOpen.value = true
}

async function saveMember() {
  if (!form.value.name.trim()) {
    alert('Please enter a member name')
    return
  }

  if (editingId.value) {
    await api.updateFamilyMember(editingId.value, form.value)
  } else {
    await api.createFamilyMember(form.value)
  }

  isModalOpen.value = false
  await loadData()
}

async function deleteMember(id: number, name: string) {
  if (confirm(t('family.deleteConfirm', { name }))) {
    await api.deleteFamilyMember(id)
    await loadData()
  }
}
</script>
