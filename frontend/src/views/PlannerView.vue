<template>
  <div class="p-4 sm:p-6 space-y-6">
    <!-- Header with Week Navigation -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-bold text-slate-100 flex items-center gap-2.5">
          <CalendarDays class="w-6 h-6 text-emerald-400" />
          <span>{{ t('planner.title') }}</span>
        </h1>
        <p class="text-slate-400 text-sm mt-0.5">{{ t('planner.subtitle') }}</p>
      </div>

      <div class="flex items-center gap-1.5 bg-slate-900 border border-slate-800 p-1.5 rounded-2xl shadow-md self-start">
        <button
          type="button"
          @click="navigateWeek(-7)"
          class="px-2.5 py-1.5 rounded-xl text-slate-400 hover:text-slate-200 hover:bg-slate-800 text-xs font-semibold flex items-center gap-1"
        >
          <ChevronLeft class="w-3.5 h-3.5" />
          <span>{{ t('planner.prev') }}</span>
        </button>
        <button
          type="button"
          @click="resetToCurrentWeek"
          class="px-3 py-1.5 rounded-xl bg-emerald-500/20 text-emerald-400 font-semibold text-xs border border-emerald-500/30"
        >
          {{ t('planner.today') }}
        </button>
        <button
          type="button"
          @click="navigateWeek(7)"
          class="px-2.5 py-1.5 rounded-xl text-slate-400 hover:text-slate-200 hover:bg-slate-800 text-xs font-semibold flex items-center gap-1"
        >
          <span>{{ t('planner.next') }}</span>
          <ChevronRight class="w-3.5 h-3.5" />
        </button>
      </div>
    </div>

    <!-- Date Range & Family Config Summary Header -->
    <div class="flex flex-wrap items-center justify-between gap-3 bg-slate-900/60 p-4 rounded-2xl border border-slate-800">
      <div class="text-sm font-semibold text-slate-300">
        {{ t('planner.showing') }}: <span class="text-emerald-400">{{ formattedDateRange }}</span>
      </div>

      <RouterLink
        to="/family"
        class="flex items-center gap-2 px-3 py-1.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-slate-200 border border-slate-700 transition-colors"
      >
        <Users class="w-3.5 h-3.5 text-emerald-400" />
        <span>
          {{
            t('planner.householdSummary', {
              members: catalog.familyMembers.length,
              meals: totalHouseholdMeals,
            })
          }}
        </span>
      </RouterLink>
    </div>

    <!-- Loading indicator -->
    <div v-if="isLoading" class="text-center py-12 text-slate-400 text-sm">
      {{ t('common.loading') }}
    </div>

    <!-- 7-Day Grid -->
    <div v-else class="grid grid-cols-1 md:grid-cols-7 gap-3">
      <div
        v-for="day in weekDays"
        :key="day.dateStr"
        class="bg-slate-900 border border-slate-800 rounded-2xl p-3 flex flex-col justify-between space-y-3"
        :class="day.isToday ? 'ring-2 ring-emerald-500/50 bg-slate-900/90' : ''"
      >
        <!-- Day Title & Ad-hoc Visitor Badge -->
        <div class="flex items-start justify-between gap-1 border-b border-slate-800 pb-2">
          <div>
            <h2 class="font-bold text-sm capitalize" :class="day.isToday ? 'text-emerald-400' : 'text-slate-200'">
              {{ day.dayName }}
            </h2>
            <span class="text-[11px] text-slate-400">{{ day.dateFormatted }}</span>
          </div>

          <div class="flex flex-col items-end gap-1">
            <span v-if="day.isToday" class="px-1.5 py-0.5 rounded text-[10px] bg-emerald-500/20 text-emerald-300 font-bold uppercase">
              {{ t('planner.today') }}
            </span>

            <!-- Visitor badge/button -->
            <button
              type="button"
              @click="openVisitorModal(day.dateStr)"
              class="px-2 py-0.5 rounded-lg text-[10px] font-semibold border transition-all flex items-center gap-1"
              :class="
                getDayVisitor(day.dateStr)
                  ? 'bg-amber-500/20 text-amber-300 border-amber-500/40'
                  : 'bg-slate-800/60 text-slate-400 border-slate-700 hover:text-slate-200'
              "
            >
              <UserPlus class="w-3 h-3" />
              <span v-if="getDayVisitor(day.dateStr)">
                +{{ getVisitorTotal(getDayVisitor(day.dateStr)!) }}
              </span>
              <span v-else>{{ t('planner.addVisitors') }}</span>
            </button>

            <span
              v-if="getDailyHeadcount(day.dateStr) > 0"
              class="text-[10px] text-slate-500"
            >
              {{ t('planner.headcountBadge', { count: getDailyHeadcount(day.dateStr) }) }}
            </span>
          </div>
        </div>

        <!-- Meal Slots -->
        <div class="space-y-2 flex-1">
          <div
            v-for="slotType in activeMealSlots"
            :key="slotType"
            class="rounded-xl border p-2 space-y-1 transition-all text-xs bg-slate-950/40 border-slate-800"
          >
            <div class="flex items-center justify-between text-[10px] uppercase tracking-wider font-semibold text-slate-400 border-b border-slate-800/60 pb-1">
              <span>{{ getSlotLabel(slotType) }}</span>
              <button
                type="button"
                @click="openAssignModal(day.dateStr, slotType)"
                class="text-emerald-400 hover:underline font-semibold text-[10px] flex items-center gap-0.5"
              >
                <Plus class="w-3 h-3" />
                <span>{{ t('planner.addMealShort') }}</span>
              </button>
            </div>

            <!-- List of assigned plans for this slot -->
            <div v-if="getSlotPlans(day.dateStr, slotType).length === 0" class="py-1 text-center text-slate-500 text-[11px]">
              {{ t('planner.emptySlot') }}
            </div>

            <div v-else class="space-y-1.5 pt-1">
              <div
                v-for="plan in getSlotPlans(day.dateStr, slotType)"
                :key="plan.id"
                class="p-1.5 rounded-lg border flex flex-col space-y-1"
                :class="
                  plan.status === 'reviewed'
                    ? 'bg-slate-800/20 border-slate-800 opacity-75'
                    : 'bg-slate-900 border-slate-700'
                "
              >
                <div class="flex items-center justify-between gap-1">
                  <span
                    class="px-1.5 py-0.5 rounded text-[9px] font-bold uppercase tracking-wider border"
                    :class="audienceBadgeClass(plan.target_audience)"
                  >
                    {{ t(`planner.audiences.${plan.target_audience}`) }}
                  </span>
                  <button
                    type="button"
                    @click="removeMealPlan(plan.id)"
                    class="text-slate-400 hover:text-rose-400 p-0.5 rounded"
                    :aria-label="t('planner.remove')"
                  >
                    <X class="w-3 h-3" />
                  </button>
                </div>

                <div class="font-semibold text-slate-100 text-xs flex items-start gap-1.5">
                  <Snowflake v-if="plan.is_freezer_meal" class="w-3.5 h-3.5 text-sky-400 shrink-0 mt-0.5" />
                  <Utensils v-else class="w-3.5 h-3.5 text-emerald-400 shrink-0 mt-0.5" />
                  <span class="line-clamp-2">
                    {{ plan.recipe?.title || plan.freezer_item?.name || t('review.freezerMeal') }}
                  </span>
                </div>

                <div v-if="plan.status !== 'reviewed'" class="pt-0.5 text-right">
                  <button
                    type="button"
                    @click="openReviewModal(plan)"
                    class="text-[10px] text-emerald-400 font-semibold hover:underline"
                  >
                    {{ t('planner.auditReview') }}
                  </button>
                </div>
                <div v-else class="text-[10px] text-emerald-400 font-bold flex items-center justify-end gap-1">
                  <Check class="w-3 h-3" />
                  <span>{{ t('planner.reviewed') }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Assign Meal Modal -->
    <BaseModal
      :is-open="isAssignModalOpen"
      :title="
        t('planner.assignTitle', {
          date: targetSlot?.dateStr,
          slot: getSlotLabel(targetSlot?.slotType || 'lunch'),
        })
      "
      @close="isAssignModalOpen = false"
    >
      <div class="space-y-4">
        <!-- Target Audience Selector -->
        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('planner.audienceLabel') }}
          </label>
          <select
            v-model="targetAudience"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          >
            <option value="all">{{ t('planner.audiences.all') }}</option>
            <option value="adult">{{ t('planner.audiences.adult') }}</option>
            <option value="child">{{ t('planner.audiences.child') }}</option>
            <option value="baby">{{ t('planner.audiences.baby') }}</option>
          </select>
        </div>

        <!-- Mode Toggle (Recipe vs Freezer) -->
        <div class="flex gap-2 p-1 bg-slate-950 rounded-xl border border-slate-800">
          <button
            type="button"
            @click="assignMode = 'recipe'"
            class="flex-1 py-1.5 rounded-lg text-xs font-semibold transition-all flex items-center justify-center gap-1.5"
            :class="assignMode === 'recipe' ? 'bg-emerald-500 text-slate-950 shadow-md' : 'text-slate-400 hover:text-slate-200'"
          >
            <BookOpen class="w-3.5 h-3.5" />
            <span>{{ t('planner.recipeCatalog') }}</span>
          </button>
          <button
            type="button"
            @click="assignMode = 'freezer'"
            class="flex-1 py-1.5 rounded-lg text-xs font-semibold transition-all flex items-center justify-center gap-1.5"
            :class="assignMode === 'freezer' ? 'bg-emerald-500 text-slate-950 shadow-md' : 'text-slate-400 hover:text-slate-200'"
          >
            <Snowflake class="w-3.5 h-3.5" />
            <span>{{ t('planner.freezerStock') }}</span>
          </button>
        </div>

        <!-- Recipe Selector -->
        <div v-if="assignMode === 'recipe'" class="space-y-2">
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider">
            {{ t('planner.selectRecipe') }}
          </label>
          <p v-if="catalog.recipes.length === 0" class="text-xs text-amber-300 bg-amber-500/10 border border-amber-500/30 rounded-xl p-3">
            {{ t('planner.noRecipesAvailable') }}
          </p>
          <select
            v-else
            v-model="selectedRecipeId"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          >
            <option :value="null" disabled>{{ t('planner.chooseRecipePlaceholder') }}</option>
            <option v-for="r in catalog.recipes" :key="r.id" :value="r.id">
              {{ r.title }} ({{ r.prep_time_min + r.cook_time_min }}m)
            </option>
          </select>
        </div>

        <!-- Freezer Item Selector -->
        <div v-else class="space-y-2">
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider">
            {{ t('planner.selectFreezer') }}
          </label>
          <p v-if="availableFreezerItems.length === 0" class="text-xs text-amber-300 bg-amber-500/10 border border-amber-500/30 rounded-xl p-3">
            {{ t('planner.noFreezerAvailable') }}
          </p>
          <select
            v-else
            v-model="selectedFreezerItemId"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          >
            <option :value="null" disabled>{{ t('planner.chooseFreezerPlaceholder') }}</option>
            <option v-for="fz in availableFreezerItems" :key="fz.id" :value="fz.id">
              {{ fz.name }} ({{ fz.quantity }} {{ t('planner.left') }})
            </option>
          </select>
        </div>
      </div>

      <template #footer>
        <button
          type="button"
          @click="isAssignModalOpen = false"
          class="px-4 py-2 rounded-xl text-xs font-medium text-slate-300 bg-slate-800 hover:bg-slate-700"
        >
          {{ t('planner.cancel') }}
        </button>
        <button
          type="button"
          @click="saveSlotAssignment"
          :disabled="!canSaveSlot"
          class="px-4 py-2 rounded-xl text-xs font-semibold bg-emerald-500 hover:bg-emerald-400 text-slate-950 shadow-md disabled:opacity-40"
        >
          {{ t('planner.saveSlot') }}
        </button>
      </template>
    </BaseModal>

    <!-- Ad-hoc Visitor Modal -->
    <BaseModal
      :is-open="isVisitorModalOpen"
      :title="t('planner.visitorsTitle', { date: activeVisitorDate })"
      @close="isVisitorModalOpen = false"
    >
      <div class="space-y-3">
        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('planner.adultVisitors') }}
          </label>
          <input
            v-model.number="visitorForm.adult_visitors"
            type="number"
            min="0"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          />
        </div>

        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('planner.childVisitors') }}
          </label>
          <input
            v-model.number="visitorForm.child_visitors"
            type="number"
            min="0"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          />
        </div>

        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('planner.babyVisitors') }}
          </label>
          <input
            v-model.number="visitorForm.baby_visitors"
            type="number"
            min="0"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          />
        </div>

        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
            {{ t('planner.visitorNotesLabel') }}
          </label>
          <input
            v-model="visitorForm.notes"
            type="text"
            :placeholder="t('planner.visitorNotesPlaceholder')"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          />
        </div>
      </div>

      <template #footer>
        <button
          v-if="getDayVisitor(activeVisitorDate)"
          type="button"
          @click="clearVisitors"
          class="mr-auto text-xs font-medium text-rose-400 hover:underline"
        >
          {{ t('planner.clearVisitors') }}
        </button>
        <button
          type="button"
          @click="isVisitorModalOpen = false"
          class="px-4 py-2 rounded-xl text-xs font-medium text-slate-300 bg-slate-800 hover:bg-slate-700"
        >
          {{ t('planner.cancel') }}
        </button>
        <button
          type="button"
          @click="saveVisitors"
          class="px-4 py-2 rounded-xl text-xs font-semibold bg-emerald-500 hover:bg-emerald-400 text-slate-950 shadow-md"
        >
          {{ t('planner.saveVisitors') }}
        </button>
      </template>
    </BaseModal>

    <!-- Review Modal Component -->
    <MealReviewModal
      :is-open="isReviewModalOpen"
      :plan="activeReviewPlan"
      @close="isReviewModalOpen = false"
      @reviewed="handleReviewed"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { RouterLink } from 'vue-router'
import {
  BookOpen,
  CalendarDays,
  Check,
  ChevronLeft,
  ChevronRight,
  Plus,
  Snowflake,
  UserPlus,
  Users,
  Utensils,
  X,
} from 'lucide-vue-next'
import type { MealPlan, DailyVisitor } from '@/api/types'
import { api } from '@/api/client'
import BaseModal from '@/components/BaseModal.vue'
import MealReviewModal from '@/components/MealReviewModal.vue'
import { useToast } from '@/composables/useToast'
import { useCatalogStore } from '@/stores/catalogStore'
import { addDays, formatLocalDate, getMonday } from '@/utils/date'

const { t, locale } = useI18n()
const toast = useToast()
const catalog = useCatalogStore()

const currentWeekStart = ref<Date>(getMonday(new Date()))
const mealPlans = ref<MealPlan[]>([])
const dailyVisitors = ref<DailyVisitor[]>([])
const isLoading = ref(false)

const isAssignModalOpen = ref(false)
const targetSlot = ref<{ dateStr: string; slotType: string } | null>(null)
const targetAudience = ref<'all' | 'adult' | 'child' | 'baby'>('all')
const assignMode = ref<'recipe' | 'freezer'>('recipe')
const selectedRecipeId = ref<number | null>(null)
const selectedFreezerItemId = ref<number | null>(null)

const isVisitorModalOpen = ref(false)
const activeVisitorDate = ref('')
const visitorForm = ref({
  adult_visitors: 0,
  child_visitors: 0,
  baby_visitors: 0,
  notes: '',
})

const isReviewModalOpen = ref(false)
const activeReviewPlan = ref<MealPlan | null>(null)

const availableFreezerItems = computed(() =>
  catalog.freezerItems.filter((f) => f.quantity > 0),
)

const activeMealSlots = computed(() => {
  const maxMeals = Math.max(3, ...catalog.familyMembers.map((m) => m.daily_meals_count))
  if (maxMeals >= 4) {
    return ['breakfast', 'lunch', 'snack', 'dinner']
  }
  return ['lunch', 'dinner', 'snack']
})

const totalHouseholdMeals = computed(() =>
  catalog.familyMembers.reduce((sum, m) => sum + m.daily_meals_count, 0),
)

const canSaveSlot = computed(() => {
  if (!targetSlot.value) return false
  return assignMode.value === 'recipe'
    ? selectedRecipeId.value !== null
    : selectedFreezerItemId.value !== null
})

function getSlotLabel(slotType: string) {
  if (['breakfast', 'lunch', 'dinner', 'snack'].includes(slotType)) {
    return t(`planner.${slotType}`)
  }
  return slotType
}

function audienceBadgeClass(aud: string) {
  switch (aud) {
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

const weekDays = computed(() => {
  const days = []
  const todayStr = formatLocalDate(new Date())
  const loc = locale.value === 'pt-BR' ? 'pt-BR' : 'en-US'

  for (let i = 0; i < 7; i++) {
    const dayDate = addDays(currentWeekStart.value, i)
    const dateStr = formatLocalDate(dayDate)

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
  await loadInitialData()
})

async function loadInitialData() {
  isLoading.value = true
  try {
    await Promise.all([
      loadWeekSlots(),
      catalog.fetchRecipes(),
      catalog.fetchFreezerItems(),
      catalog.fetchFamilyMembers(),
    ])
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  } finally {
    isLoading.value = false
  }
}

async function loadWeekSlots() {
  const startStr = weekDays.value[0].dateStr
  const endStr = weekDays.value[6].dateStr
  const [plans, vList] = await Promise.all([
    api.getMealPlans(startStr, endStr),
    api.getVisitors(startStr, endStr),
  ])
  mealPlans.value = plans
  dailyVisitors.value = vList
}

async function handleReviewed() {
  try {
    await Promise.all([loadWeekSlots(), catalog.fetchFreezerItems(true)])
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

function getSlotPlans(dateStr: string, slotType: string): MealPlan[] {
  return mealPlans.value.filter((p) => p.plan_date === dateStr && p.meal_type === slotType)
}

function getDayVisitor(dateStr: string): DailyVisitor | undefined {
  return dailyVisitors.value.find((v) => v.visit_date === dateStr)
}

function getVisitorTotal(v: DailyVisitor): number {
  return (v.adult_visitors || 0) + (v.child_visitors || 0) + (v.baby_visitors || 0)
}

function getDailyHeadcount(dateStr: string): number {
  const visitor = getDayVisitor(dateStr)
  return catalog.familyMembers.length + (visitor ? getVisitorTotal(visitor) : 0)
}

async function navigateWeek(days: number) {
  currentWeekStart.value = addDays(currentWeekStart.value, days)
  try {
    await loadWeekSlots()
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

async function resetToCurrentWeek() {
  currentWeekStart.value = getMonday(new Date())
  try {
    await loadWeekSlots()
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

function openAssignModal(dateStr: string, slotType: string) {
  targetSlot.value = { dateStr, slotType }
  targetAudience.value = 'all'
  assignMode.value = 'recipe'
  selectedRecipeId.value = catalog.recipes.length > 0 ? catalog.recipes[0].id : null
  selectedFreezerItemId.value =
    availableFreezerItems.value.length > 0 ? availableFreezerItems.value[0].id : null
  isAssignModalOpen.value = true
}

async function saveSlotAssignment() {
  if (!targetSlot.value || !canSaveSlot.value) return

  const isFreezer = assignMode.value === 'freezer'
  try {
    await api.saveMealPlan({
      plan_date: targetSlot.value.dateStr,
      meal_type: targetSlot.value.slotType,
      target_audience: targetAudience.value,
      recipe_id: isFreezer ? null : selectedRecipeId.value,
      freezer_item_id: isFreezer ? selectedFreezerItemId.value : null,
      is_freezer_meal: isFreezer,
    })
    isAssignModalOpen.value = false
    toast.success(t('planner.slotSaved'))
    await loadWeekSlots()
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

async function removeMealPlan(planId: number) {
  try {
    await api.deleteMealPlan(planId)
    mealPlans.value = mealPlans.value.filter((p) => p.id !== planId)
    toast.success(t('planner.slotRemoved'))
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

function openVisitorModal(dateStr: string) {
  activeVisitorDate.value = dateStr
  const existing = getDayVisitor(dateStr)
  visitorForm.value = existing
    ? {
        adult_visitors: existing.adult_visitors,
        child_visitors: existing.child_visitors,
        baby_visitors: existing.baby_visitors,
        notes: existing.notes || '',
      }
    : {
        adult_visitors: 0,
        child_visitors: 0,
        baby_visitors: 0,
        notes: '',
      }
  isVisitorModalOpen.value = true
}

async function saveVisitors() {
  if (!activeVisitorDate.value) return
  try {
    await api.saveVisitor({
      visit_date: activeVisitorDate.value,
      adult_visitors: Math.max(0, visitorForm.value.adult_visitors || 0),
      child_visitors: Math.max(0, visitorForm.value.child_visitors || 0),
      baby_visitors: Math.max(0, visitorForm.value.baby_visitors || 0),
      notes: visitorForm.value.notes,
    })
    isVisitorModalOpen.value = false
    toast.success(t('planner.visitorsSaved'))
    await loadWeekSlots()
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

async function clearVisitors() {
  const existing = getDayVisitor(activeVisitorDate.value)
  if (!existing) return
  try {
    await api.deleteVisitor(existing.id)
    isVisitorModalOpen.value = false
    toast.success(t('planner.visitorsCleared'))
    await loadWeekSlots()
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  }
}

function openReviewModal(plan: MealPlan) {
  activeReviewPlan.value = plan
  isReviewModalOpen.value = true
}
</script>
