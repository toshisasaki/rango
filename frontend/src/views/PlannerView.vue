<template>
  <div class="p-4 sm:p-6 space-y-6">
    <!-- Header with Week Navigation -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-bold text-slate-100 flex items-center gap-2">
          <span>📅</span> {{ t('planner.title') }}
        </h1>
        <p class="text-slate-400 text-sm">{{ t('planner.subtitle') }}</p>
      </div>

      <div class="flex items-center gap-2 bg-slate-900 border border-slate-800 p-1.5 rounded-2xl shadow-md self-start">
        <button @click="navigateWeek(-7)" class="p-2 rounded-xl text-slate-400 hover:text-slate-200 hover:bg-slate-800 text-xs font-bold">
          {{ t('planner.prev') }}
        </button>
        <button @click="resetToCurrentWeek" class="px-3 py-1.5 rounded-xl bg-emerald-500/20 text-emerald-400 font-semibold text-xs border border-emerald-500/30">
          {{ t('planner.today') }}
        </button>
        <button @click="navigateWeek(7)" class="p-2 rounded-xl text-slate-400 hover:text-slate-200 hover:bg-slate-800 text-xs font-bold">
          {{ t('planner.next') }}
        </button>
      </div>
    </div>

    <!-- Date Range Header -->
    <div class="text-sm font-semibold text-slate-300 bg-slate-900/40 px-4 py-2 rounded-xl border border-slate-800/80 inline-block">
      {{ t('planner.showing') }}: {{ formattedDateRange }}
    </div>

    <!-- 7-Day Grid -->
    <div class="grid grid-cols-1 md:grid-cols-7 gap-3">
      <div
        v-for="day in weekDays"
        :key="day.dateStr"
        class="bg-slate-900 border border-slate-800 rounded-2xl p-3 flex flex-col justify-between space-y-3"
        :class="day.isToday ? 'ring-2 ring-emerald-500/50 bg-slate-900/90' : ''"
      >
        <!-- Day Title -->
        <div class="flex items-center justify-between border-b border-slate-800 pb-2">
          <div>
            <h2 class="font-bold text-sm" :class="day.isToday ? 'text-emerald-400' : 'text-slate-200'">
              {{ day.dayName }}
            </h2>
            <span class="text-[11px] text-slate-400">{{ day.dateFormatted }}</span>
          </div>
          <span v-if="day.isToday" class="px-1.5 py-0.5 rounded text-[10px] bg-emerald-500/20 text-emerald-300 font-bold uppercase">
            {{ t('planner.today') }}
          </span>
        </div>

        <!-- Meal Slots (Lunch, Dinner, Snack) -->
        <div class="space-y-2.5 flex-1">
          <div
            v-for="slotType in (['lunch', 'dinner', 'snack'] as const)"
            :key="slotType"
            class="rounded-xl border p-2.5 space-y-1.5 transition-all text-xs"
            :class="[
              getSlotPlan(day.dateStr, slotType)
                ? getSlotPlan(day.dateStr, slotType)?.status === 'reviewed'
                  ? 'bg-slate-800/20 border-slate-800/60 opacity-75'
                  : 'bg-slate-800/60 border-slate-700/80'
                : 'bg-slate-950/40 border-dashed border-slate-800 hover:border-slate-700'
            ]"
          >
            <div class="flex items-center justify-between text-[11px] uppercase tracking-wider font-semibold text-slate-400">
              <span>{{ t(`planner.${slotType}`) }}</span>
              <span v-if="getSlotPlan(day.dateStr, slotType)?.status === 'reviewed'" class="text-emerald-400 flex items-center gap-1 font-bold">
                {{ t('planner.reviewed') }}
              </span>
            </div>

            <!-- Empty Slot State -->
            <div v-if="!getSlotPlan(day.dateStr, slotType)" class="py-1">
              <button
                @click="openAssignModal(day.dateStr, slotType)"
                class="w-full text-center text-slate-400 hover:text-emerald-400 font-medium text-xs flex items-center justify-center gap-1 py-1"
              >
                <span>➕</span> {{ t('planner.assignMeal') }}
              </button>
            </div>

            <!-- Assigned Slot State -->
            <div v-else class="space-y-1.5">
              <div class="font-bold text-slate-100 text-xs flex items-start gap-1">
                <span>{{ getSlotPlan(day.dateStr, slotType)?.is_freezer_meal ? '🧊' : '🍲' }}</span>
                <span class="line-clamp-2">
                  {{ getSlotPlan(day.dateStr, slotType)?.recipe?.title || getSlotPlan(day.dateStr, slotType)?.freezer_item?.name }}
                </span>
              </div>

              <!-- Actions -->
              <div class="flex items-center justify-between pt-1 border-t border-slate-800 text-[11px]">
                <button
                  v-if="getSlotPlan(day.dateStr, slotType)?.status !== 'reviewed'"
                  @click="openReviewModal(getSlotPlan(day.dateStr, slotType)!)"
                  class="text-emerald-400 hover:underline font-semibold"
                >
                  {{ t('planner.auditReview') }}
                </button>
                <button
                  @click="removeMealPlan(getSlotPlan(day.dateStr, slotType)!.id)"
                  class="text-slate-400 hover:text-rose-400 ml-auto"
                >
                  {{ t('planner.remove') }}
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Assign Meal Modal -->
    <div v-if="isAssignModalOpen" class="fixed inset-0 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4 z-50">
      <div class="bg-slate-900 border border-slate-800 rounded-2xl p-6 max-w-md w-full shadow-2xl space-y-4">
        <div class="flex justify-between items-center border-b border-slate-800 pb-3">
          <h2 class="text-lg font-bold text-slate-100">
            {{ t('planner.assignTitle', { date: targetSlot?.dateStr, slot: t(`planner.${targetSlot?.slotType}`).toUpperCase() }) }}
          </h2>
          <button @click="isAssignModalOpen = false" class="text-slate-400 hover:text-slate-200 text-xl font-bold">✕</button>
        </div>

        <!-- Mode Toggle (Recipe vs Freezer) -->
        <div class="flex gap-2 p-1 bg-slate-950 rounded-xl border border-slate-800">
          <button
            @click="assignMode = 'recipe'"
            class="flex-1 py-1.5 rounded-lg text-xs font-semibold transition-all"
            :class="assignMode === 'recipe' ? 'bg-emerald-500 text-slate-950 shadow-md' : 'text-slate-400 hover:text-slate-200'"
          >
            {{ t('planner.recipeCatalog') }}
          </button>
          <button
            @click="assignMode = 'freezer'"
            class="flex-1 py-1.5 rounded-lg text-xs font-semibold transition-all"
            :class="assignMode === 'freezer' ? 'bg-emerald-500 text-slate-950 shadow-md' : 'text-slate-400 hover:text-slate-200'"
          >
            {{ t('planner.freezerStock') }}
          </button>
        </div>

        <!-- Recipe Selector -->
        <div v-if="assignMode === 'recipe'" class="space-y-2">
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider">{{ t('planner.selectRecipe') }}</label>
          <select
            v-model="selectedRecipeId"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          >
            <option :value="null" disabled>{{ t('planner.chooseRecipePlaceholder') }}</option>
            <option v-for="r in recipes" :key="r.id" :value="r.id">
              {{ r.title }} ({{ r.prep_time_min + r.cook_time_min }}m)
            </option>
          </select>
        </div>

        <!-- Freezer Item Selector -->
        <div v-else class="space-y-2">
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider">{{ t('planner.selectFreezer') }}</label>
          <select
            v-model="selectedFreezerItemId"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          >
            <option :value="null" disabled>{{ t('planner.chooseFreezerPlaceholder') }}</option>
            <option v-for="fz in freezerItems" :key="fz.id" :value="fz.id">
              {{ fz.name }} ({{ fz.quantity }} {{ t('planner.left') }})
            </option>
          </select>
        </div>

        <div class="flex justify-end gap-2 pt-2">
          <button @click="isAssignModalOpen = false" class="px-4 py-2 rounded-xl text-xs font-medium text-slate-400 bg-slate-800/40">
            {{ t('planner.cancel') }}
          </button>
          <button @click="saveSlotAssignment" class="px-4 py-2 rounded-xl text-xs font-semibold bg-emerald-500 hover:bg-emerald-400 text-slate-950 shadow-md">
            {{ t('planner.saveSlot') }}
          </button>
        </div>
      </div>
    </div>

    <!-- Review Modal Component -->
    <MealReviewModal
      :isOpen="isReviewModalOpen"
      :plan="activeReviewPlan"
      @close="isReviewModalOpen = false"
      @reviewed="loadPlannerData"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import type { MealPlan, Recipe, FreezerItem } from '@/api/types'
import { api } from '@/api/client'
import MealReviewModal from '@/components/MealReviewModal.vue'

const { t, locale } = useI18n()

const currentWeekStart = ref<Date>(getMonday(new Date()))
const mealPlans = ref<MealPlan[]>([])
const recipes = ref<Recipe[]>([])
const freezerItems = ref<FreezerItem[]>([])

const isAssignModalOpen = ref(false)
const targetSlot = ref<{ dateStr: string; slotType: 'lunch' | 'dinner' | 'snack' } | null>(null)
const assignMode = ref<'recipe' | 'freezer'>('recipe')
const selectedRecipeId = ref<number | null>(null)
const selectedFreezerItemId = ref<number | null>(null)

const isReviewModalOpen = ref(false)
const activeReviewPlan = ref<MealPlan | null>(null)

function getMonday(d: Date): Date {
  const date = new Date(d)
  const day = date.getDay()
  const diff = date.getDate() - day + (day === 0 ? -6 : 1)
  return new Date(date.setDate(diff))
}

function formatDateStr(d: Date): string {
  return d.toISOString().split('T')[0]
}

const weekDays = computed(() => {
  const days = []
  const todayStr = formatDateStr(new Date())
  const loc = locale.value === 'pt-BR' ? 'pt-BR' : 'en-US'

  for (let i = 0; i < 7; i++) {
    const dayDate = new Date(currentWeekStart.value)
    dayDate.setDate(dayDate.getDate() + i)
    const dateStr = formatDateStr(dayDate)

    days.push({
      dateStr,
      dateFormatted: dayDate.toLocaleDateString(loc, { month: 'short', day: 'numeric' }),
      dayName: dayDate.toLocaleDateString(loc, { weekday: 'short' }),
      isToday: dateStr === todayStr,
    })
  }
  return days
})

const formattedDateRange = computed(() => {
  if (weekDays.value.length === 0) return ''
  return `${weekDays.value[0].dateFormatted} - ${weekDays.value[6].dateFormatted}`
})

onMounted(async () => {
  await loadPlannerData()
})

async function loadPlannerData() {
  const startStr = weekDays.value[0].dateStr
  const endStr = weekDays.value[6].dateStr

  const [plans, rList, fzList] = await Promise.all([
    api.getMealPlans(startStr, endStr),
    api.getRecipes(),
    api.getFreezerItems(),
  ])

  mealPlans.value = plans
  recipes.value = rList
  freezerItems.value = fzList.filter(f => f.quantity > 0)
}

function getSlotPlan(dateStr: string, slotType: 'lunch' | 'dinner' | 'snack'): MealPlan | undefined {
  return mealPlans.value.find(p => p.plan_date === dateStr && p.meal_type === slotType)
}

function navigateWeek(days: number) {
  const next = new Date(currentWeekStart.value)
  next.setDate(next.getDate() + days)
  currentWeekStart.value = next
  loadPlannerData()
}

function resetToCurrentWeek() {
  currentWeekStart.value = getMonday(new Date())
  loadPlannerData()
}

function openAssignModal(dateStr: string, slotType: 'lunch' | 'dinner' | 'snack') {
  targetSlot.value = { dateStr, slotType }
  assignMode.value = 'recipe'
  selectedRecipeId.value = recipes.value.length > 0 ? recipes.value[0].id : null
  selectedFreezerItemId.value = freezerItems.value.length > 0 ? freezerItems.value[0].id : null
  isAssignModalOpen.value = true
}

async function saveSlotAssignment() {
  if (!targetSlot.value) return

  const isFreezer = assignMode.value === 'freezer'
  await api.saveMealPlan({
    plan_date: targetSlot.value.dateStr,
    meal_type: targetSlot.value.slotType,
    recipe_id: isFreezer ? null : selectedRecipeId.value,
    freezer_item_id: isFreezer ? selectedFreezerItemId.value : null,
    is_freezer_meal: isFreezer,
  })

  isAssignModalOpen.value = false
  await loadPlannerData()
}

async function removeMealPlan(planId: number) {
  await api.deleteMealPlan(planId)
  await loadPlannerData()
}

function openReviewModal(plan: MealPlan) {
  activeReviewPlan.value = plan
  isReviewModalOpen.value = true
}
</script>
