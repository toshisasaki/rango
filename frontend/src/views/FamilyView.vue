<template>
  <div class="p-4 sm:p-6 space-y-6">
    <!-- Header -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-bold text-slate-100 flex items-center gap-2.5">
          <Users class="w-6 h-6 text-emerald-400" />
          <span>{{ t('family.title') }}</span>
        </h1>
        <p class="text-slate-400 text-sm mt-0.5">{{ t('family.subtitle') }}</p>
      </div>

      <button
        type="button"
        @click="openModal()"
        class="flex items-center justify-center gap-2 px-4 py-2.5 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold text-sm rounded-xl shadow-lg shadow-emerald-500/20 transition-all self-start"
      >
        <Plus class="w-4 h-4" />
        <span>{{ t('family.addMember') }}</span>
      </button>
    </div>

    <!-- Summary Stats Bar -->
    <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
      <div class="bg-slate-900 border border-slate-800 rounded-2xl p-4 flex items-center gap-4">
        <div class="w-12 h-12 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 flex items-center justify-center">
          <Users class="w-6 h-6" />
        </div>
        <div>
          <span class="text-xs text-slate-400 font-medium uppercase tracking-wider">
            {{ t('family.totalMembers') }}
          </span>
          <h2 class="text-2xl font-bold text-slate-100">{{ members.length }}</h2>
        </div>
      </div>

      <div class="bg-slate-900 border border-slate-800 rounded-2xl p-4 flex items-center gap-4">
        <div class="w-12 h-12 rounded-xl bg-amber-500/10 border border-amber-500/20 text-amber-300 flex items-center justify-center">
          <Utensils class="w-6 h-6" />
        </div>
        <div>
          <span class="text-xs text-slate-400 font-medium uppercase tracking-wider">
            {{ t('family.totalMealsPerDay') }}
          </span>
          <h2 class="text-2xl font-bold text-slate-100">{{ totalMealsPerDay }}</h2>
        </div>
      </div>

      <div class="bg-slate-900 border border-slate-800 rounded-2xl p-4 flex items-center gap-4">
        <div class="w-12 h-12 rounded-xl bg-teal-500/10 border border-teal-500/20 text-teal-300 flex items-center justify-center">
          <Baby class="w-6 h-6" />
        </div>
        <div>
          <span class="text-xs text-slate-400 font-medium uppercase tracking-wider">
            {{ t('family.breakdown') }}
          </span>
          <p class="text-xs text-slate-200 font-semibold mt-1">
            {{ t('family.typePlurals.adult', adultCount) }} •
            {{ t('family.typePlurals.child', childCount) }} •
            {{ t('family.typePlurals.baby', babyCount) }}
          </p>
        </div>
      </div>
    </div>

    <!-- Loading / Empty State -->
    <div v-if="isLoading" class="text-center py-12 text-slate-400 text-sm">
      {{ t('common.loading') }}
    </div>

    <div
      v-else-if="members.length === 0"
      class="text-center py-12 bg-slate-900/40 rounded-2xl border border-slate-800 space-y-4"
    >
      <Users class="w-10 h-10 text-slate-600 mx-auto" />
      <p class="text-slate-400 text-sm">{{ t('family.emptyState') }}</p>
      <div class="flex flex-wrap justify-center gap-2">
        <button
          type="button"
          @click="seedSampleFamily"
          class="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-emerald-400 border border-slate-700 text-xs font-semibold"
        >
          {{ t('family.loadSampleCta') }}
        </button>
        <button
          type="button"
          @click="openModal()"
          class="px-4 py-2 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-slate-950 text-xs font-semibold"
        >
          {{ t('family.addMember') }}
        </button>
      </div>
    </div>

    <!-- Family Member Cards -->
    <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      <div
        v-for="member in members"
        :key="member.id"
        class="bg-slate-900 border border-slate-800 rounded-2xl p-5 flex flex-col justify-between space-y-4 shadow-sm hover:border-slate-700 transition-all"
      >
        <div class="space-y-2">
          <div class="flex items-start justify-between gap-2">
            <div class="flex items-center gap-3">
              <div
                class="w-10 h-10 rounded-xl border flex items-center justify-center"
                :class="typeBadgeClass(member.member_type)"
              >
                <component :is="typeIconComponent(member.member_type)" class="w-5 h-5" />
              </div>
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
              <button
                type="button"
                @click="openModal(member)"
                class="p-1.5 rounded-lg text-slate-400 hover:text-slate-100 hover:bg-slate-800"
                :aria-label="t('common.edit')"
              >
                <Pencil class="w-3.5 h-3.5" />
              </button>
              <button
                type="button"
                @click="memberToDelete = member"
                class="p-1.5 rounded-lg text-slate-400 hover:text-rose-400 hover:bg-slate-800"
                :aria-label="t('common.delete')"
              >
                <Trash2 class="w-3.5 h-3.5" />
              </button>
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
            <span class="text-xs text-slate-400">{{ t('family.mealsUnit') }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Create / Edit Member Modal -->
    <BaseModal
      :is-open="isModalOpen"
      :title="editingId ? t('family.editTitle') : t('family.createTitle')"
      @close="isModalOpen = false"
    >
      <div class="space-y-3">
        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('family.name') }}
          </label>
          <input
            v-model="form.name"
            type="text"
            :placeholder="t('family.namePlaceholder')"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          />
        </div>

        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('family.type') }}
          </label>
          <select
            v-model="form.member_type"
            @change="onTypeChange"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          >
            <option value="adult">{{ t('family.types.adult') }}</option>
            <option value="child">{{ t('family.types.child') }}</option>
            <option value="baby">{{ t('family.types.baby') }}</option>
          </select>
        </div>

        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('family.mealsPerDay') }}
          </label>
          <input
            v-model.number="form.daily_meals_count"
            type="number"
            min="1"
            max="10"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          />
        </div>

        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('family.notes') }}
          </label>
          <input
            v-model="form.notes"
            type="text"
            :placeholder="t('family.notesPlaceholder')"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          />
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
          @click="saveMember"
          class="px-4 py-2 rounded-xl text-xs font-semibold bg-emerald-500 hover:bg-emerald-400 text-slate-950 shadow-md"
        >
          {{ t('family.saveMember') }}
        </button>
      </template>
    </BaseModal>

    <!-- Delete Member Confirmation -->
    <ConfirmDialog
      :is-open="Boolean(memberToDelete)"
      :title="t('common.confirmDeleteTitle')"
      :message="t('family.deleteConfirm', { name: memberToDelete?.name || '' })"
      :confirm-label="t('common.delete')"
      danger
      @cancel="memberToDelete = null"
      @confirm="executeDelete"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { Baby, Pencil, Plus, Smile, Trash2, User, Users, Utensils } from 'lucide-vue-next'
import type { FamilyMember } from '@/api/types'
import { api } from '@/api/client'
import BaseModal from '@/components/BaseModal.vue'
import ConfirmDialog from '@/components/ConfirmDialog.vue'
import { useToast } from '@/composables/useToast'
import { useCatalogStore } from '@/stores/catalogStore'

const { t } = useI18n()
const toast = useToast()
const catalog = useCatalogStore()

const members = ref<FamilyMember[]>([])
const isLoading = ref(false)
const isModalOpen = ref(false)
const editingId = ref<number | null>(null)
const memberToDelete = ref<FamilyMember | null>(null)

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
  isLoading.value = true
  try {
    members.value = await catalog.fetchFamilyMembers(true)
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  } finally {
    isLoading.value = false
  }
}

async function seedSampleFamily() {
  try {
    await api.createFamilyMember({
      name: `${t('family.types.adult')} 1`,
      member_type: 'adult',
      daily_meals_count: 3,
    })
    await api.createFamilyMember({
      name: `${t('family.types.adult')} 2`,
      member_type: 'adult',
      daily_meals_count: 3,
    })
    await api.createFamilyMember({
      name: t('family.types.baby'),
      member_type: 'baby',
      daily_meals_count: 4,
    })
    toast.success(t('family.memberSaved'))
    await loadData()
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

const totalMealsPerDay = computed(() =>
  members.value.reduce((sum, m) => sum + m.daily_meals_count, 0),
)

const adultCount = computed(() => members.value.filter((m) => m.member_type === 'adult').length)
const childCount = computed(() => members.value.filter((m) => m.member_type === 'child').length)
const babyCount = computed(() => members.value.filter((m) => m.member_type === 'baby').length)

function typeIconComponent(type: string) {
  switch (type) {
    case 'baby':
      return Baby
    case 'child':
      return Smile
    default:
      return User
  }
}

function typeBadgeClass(type: string) {
  switch (type) {
    case 'adult':
      return 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30'
    case 'child':
      return 'bg-teal-500/20 text-teal-300 border-teal-500/30'
    case 'baby':
      return 'bg-amber-500/20 text-amber-300 border-amber-500/30'
    default:
      return 'bg-slate-800 text-slate-300 border-slate-700'
  }
}

function onTypeChange() {
  form.value.daily_meals_count =
    form.value.member_type === 'baby' || form.value.member_type === 'child' ? 4 : 3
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
    toast.error(t('family.enterNameAlert'))
    return
  }

  const payload = {
    ...form.value,
    name: form.value.name.trim(),
    daily_meals_count: Math.min(10, Math.max(1, form.value.daily_meals_count || 3)),
  }

  try {
    if (editingId.value) {
      await api.updateFamilyMember(editingId.value, payload)
    } else {
      await api.createFamilyMember(payload)
    }
    toast.success(t('family.memberSaved'))
    isModalOpen.value = false
    await loadData()
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

async function executeDelete() {
  const target = memberToDelete.value
  if (!target) return
  memberToDelete.value = null
  try {
    await api.deleteFamilyMember(target.id)
    toast.success(t('family.memberDeleted'))
    await loadData()
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}
</script>
