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

    <!-- Date Range & Family Config Summary Header -->
    <div class="flex flex-wrap items-center justify-between gap-3 bg-slate-900/60 p-4 rounded-2xl border border-slate-800">
      <div class="text-sm font-semibold text-slate-300">
        {{ t('planner.showing') }}: <span class="text-emerald-400">{{ formattedDateRange }}</span>
      </div>

      <RouterLink
        to="/family"
        class="flex items-center gap-2 px-3 py-1.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-slate-200 border border-slate-700"
      >
        <span>👨‍👩‍👧‍👦</span>
        <span>{{ familyMembers.length }} membros ({{ totalHouseholdMeals }} refeições/dia)</span>
      </RouterLink>
    </div>

    <!-- 7-Day Grid -->
    <div class="grid grid-cols-1 md:grid-cols-7 gap-3">
      <div
        v-for="day in weekDays"
        :key="day.dateStr"
        class="bg-slate-900 border border-slate-800 rounded-2xl p-3 flex flex-col justify-between space-y-3"
        :class="day.isToday ? 'ring-2 ring-emerald-500/50 bg-slate-900/90' : ''"
      >
        <!-- Day Title & Ad-hoc Visitor Badge -->
        <div class="flex items-center justify-between border-b border-slate-800 pb-2">
          <div>
            <h2 class="font-bold text-sm" :class="day.isToday ? 'text-emerald-400' : 'text-slate-200'">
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
              @click="openVisitorModal(day.dateStr)"
              class="px-2 py-0.5 rounded-lg text-[10px] font-semibold border transition-all flex items-center gap-1"
              :class="getDayVisitor(day.dateStr) ? 'bg-amber-500/20 text-amber-300 border-amber-500/40' : 'bg-slate-800/60 text-slate-400 border-slate-700 hover:text-slate-200'"
            >
              <span>🎉</span>
              <span v-if="getDayVisitor(day.dateStr)">
                +{{ getVisitorTotal(getDayVisitor(day.dateStr)!) }}
              </span>
              <span v-else>{{ t('planner.addVisitors') }}</span>
            </button>
          </div>
        </div>

        <!-- Meal Slots (Breakfast, Lunch, Dinner, Snack) -->
        <div class="space-y-2 flex-1">
          <div
            v-for="slotType in activeMealSlots"
            :key="slotType"
            class="rounded-xl border p-2 space-y-1 transition-all text-xs bg-slate-950/40 border-slate-800"
          >
            <div class="flex items-center justify-between text-[10px] uppercase tracking-wider font-semibold text-slate-400 border-b border-slate-800/60 pb-1">
              <span>{{ getSlotLabel(slotType) }}</span>
              <button
                @click="openAssignModal(day.dateStr, slotType)"
                class="text-emerald-400 hover:underline font-semibold text-[10px]"
              >
                + Refeição
              </button>
            </div>

            <!-- List of assigned plans for this slot (by target_audience) -->
            <div v-if="getSlotPlans(day.dateStr, slotType).length === 0" class="py-1 text-center text-slate-500 text-[11px]">
              Vazio
            </div>

            <div v-else class="space-y-1.5 pt-1">
              <div
                v-for="plan in getSlotPlans(day.dateStr, slotType)"
                :key="plan.id"
                class="p-1.5 rounded-lg border flex flex-col space-y-1"
                :class="plan.status === 'reviewed' ? 'bg-slate-800/20 border-slate-800 opacity-75' : 'bg-slate-900 border-slate-700'"
              >
                <div class="flex items-center justify-between">
                  <span class="px-1.5 py-0.5 rounded text-[9px] font-bold uppercase tracking-wider border" :class="audienceBadgeClass(plan.target_audience)">
                    {{ t(`planner.audiences.${plan.target_audience}`) }}
                  </span>
                  <button @click="removeMealPlan(plan.id)" class="text-slate-400 hover:text-rose-400 text-[10px]">✕</button>
                </div>

                <div class="font-semibold text-slate-100 text-xs flex items-start gap-1">
                  <span>{{ plan.is_freezer_meal ? '🧊' : '🍲' }}</span>
                  <span class="line-clamp-2">
                    {{ plan.recipe?.title || plan.freezer_item?.name }}
                  </span>
                </div>

                <div v-if="plan.status !== 'reviewed'" class="pt-0.5 text-right">
                  <button @click="openReviewModal(plan)" class="text-[10px] text-emerald-400 font-semibold hover:underline">
                    {{ t('planner.auditReview') }}
                  </button>
                </div>
                <div v-else class="text-[9px] text-emerald-400 font-bold text-right">
                  {{ t('planner.reviewed') }}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Assign Meal Modal (Supports Target Audience Selector) -->
    <div v-if="isAssignModalOpen" class="fixed inset-0 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4 z-50">
      <div class="bg-slate-900 border border-slate-800 rounded-2xl p-6 max-w-md w-full shadow-2xl space-y-4">
        <div class="flex justify-between items-center border-b border-slate-800 pb-3">
          <h2 class="text-lg font-bold text-slate-100">
            {{ t('planner.assignTitle', { date: targetSlot?.dateStr, slot: getSlotLabel(targetSlot?.slotType || 'lunch').toUpperCase() }) }}
          </h2>
          <button @click="isAssignModalOpen = false" class="text-slate-400 hover:text-slate-200 text-xl font-bold">✕</button>
        </div>

        <!-- Target Audience Selector -->
        <div>
          <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">{{ t('planner.audienceLabel') }}</label>
          <select
            v-model="targetAudience"
            class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
          >
            <option value="all">👨‍👩‍👧‍👦 {{ t('planner.audiences.all') }}</option>
            <option value="adult">🧑 {{ t('planner.audiences.adult') }}</option>
            <option value="child">🧒 {{ t('planner.audiences.child') }}</option>
            <option value="baby">👶 {{ t('planner.audiences.baby') }}</option>
          </select>
        </div>

        <!-- Mode Toggle (Recipe vs Freezer) -->
        <div class="flex gap-2 p-1 bg-slate-950 rounded-xl border border-slate-800">
          <button
            @click="assignMode = 'recipe'"
            class="flex-1 py-1.5 rounded-lg text-xs font-semibold transition-all"
            :class="assignMode === 'recipe' ? 'bg-emerald-500 text-slate-950 shadow-md' : 'text-slate-400 hover:text-slate-200'"
          >
            📖 {{ t('planner.recipeCatalog') }}
          </button>
          <button
            @click="assignMode = 'freezer'"
            class="flex-1 py-1.5 rounded-lg text-xs font-semibold transition-all"
            :class="assignMode === 'freezer' ? 'bg-emerald-500 text-slate-950 shadow-md' : 'text-slate-400 hover:text-slate-200'"
          >
            🧊 {{ t('planner.freezerStock') }}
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

        <div class="flex justify-end gap-2 pt-2 border-t border-slate-800">
          <button @click="isAssignModalOpen = false" class="px-4 py-2 rounded-xl text-xs font-medium text-slate-400 bg-slate-800/40">
            {{ t('planner.cancel') }}
          </button>
          <button @click="saveSlotAssignment" class="px-4 py-2 rounded-xl text-xs font-semibold bg-emerald-500 hover:bg-emerald-400 text-slate-950 shadow-md">
            {{ t('planner.saveSlot') }}
          </button>
        </div>
      </div>
    </div>

    <!-- Ad-hoc Visitor Modal -->
    <div v-if="isVisitorModalOpen" class="fixed inset-0 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4 z-50">
      <div class="bg-slate-900 border border-slate-800 rounded-2xl p-6 max-w-md w-full shadow-2xl space-y-4">
        <div class="flex justify-between items-center border-b border-slate-800 pb-3">
          <h2 class="text-lg font-bold text-slate-100">
            {{ t('planner.visitorsTitle', { date: activeVisitorDate }) }}
          </h2>
          <button @click="isVisitorModalOpen = false" class="text-slate-400 hover:text-slate-200 text-xl font-bold">✕</button>
        </div>

        <div class="space-y-3">
          <div>
            <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">{{ t('planner.adultVisitors') }}</label>
            <input
              v-model.number="visitorForm.adult_visitors"
              type="number"
              min="0"
              class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
            />
          </div>

          <div>
            <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">{{ t('planner.childVisitors') }}</label>
            <input
              v-model.number="visitorForm.child_visitors"
              type="number"
              min="0"
              class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
            />
          </div>

          <div>
            <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">{{ t('planner.babyVisitors') }}</label>
            <input
              v-model.number="visitorForm.baby_visitors"
              type="number"
              min="0"
              class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
            />
          </div>

          <div>
            <label class="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">Notas / Descrição</label>
            <input
              v-model="visitorForm.notes"
              type="text"
              placeholder="ex.: Avós vindo para almoço no fim de semana"
              class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
            />
          </div>
        </div>

        <div class="flex justify-between items-center pt-2 border-t border-slate-800">
          <button
            v-if="getDayVisitor(activeVisitorDate)"
            @click="clearVisitors"
            class="text-xs font-medium text-rose-400 hover:underline"
          >
            {{ t('planner.clearVisitors') }}
          </button>
          <div class="flex gap-2 ml-auto">
            <button @click="isVisitorModalOpen = false" class="px-4 py-2 rounded-xl text-xs font-medium text-slate-400 bg-slate-800/40">
              {{ t('planner.cancel') }}
            </button>
            <button @click="saveVisitors" class="px-4 py-2 rounded-xl text-xs font-semibold bg-emerald-500 hover:bg-emerald-400 text-slate-950 shadow-md">
              {{ t('planner.saveVisitors') }}
            </button>
          </div>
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
import { RouterLink } from 'vue-router'
import type { MealPlan, Recipe, FreezerItem, FamilyMember, DailyVisitor } from '@/api/types'
import { api } from '@/api/client'
import MealReviewModal from '@/components/MealReviewModal.vue'

const { t, locale } = useI18n()

const currentWeekStart = ref<Date>(getMonday(new Date()))
const mealPlans = ref<MealPlan[]>([])
const recipes = ref<Recipe[]>([])
const freezerItems = ref<FreezerItem[]>([])
const familyMembers = ref<FamilyMember[]>([])
const dailyVisitors = ref<DailyVisitor[]>([])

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

const activeMealSlots = computed(() => {
  const maxMeals = Math.max(3, ...familyMembers.value.map(m => m.daily_meals_count))
  if (maxMeals >= 4) {
    return ['breakfast', 'lunch', 'snack', 'dinner']
  }
  return ['lunch', 'dinner', 'snack']
})

const totalHouseholdMeals = computed(() => {
  return familyMembers.value.reduce((sum, m) => sum + m.daily_meals_count, 0)
})

function getSlotLabel(slotType: string) {
  if (['breakfast', 'lunch', 'dinner', 'snack'].includes(slotType)) {
    return t(`planner.${slotType}`)
  }
  return slotType
}

function audienceBadgeClass(aud: string) {
  switch (aud) {
    case 'adult': return 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30'
    case 'child': return 'bg-teal-500/20 text-teal-300 border-teal-500/30'
    case 'baby': return 'bg-amber-500/20 text-amber-300 border-amber-500/30'
    default: return 'bg-slate-800 text-slate-300 border-slate-700'
  }
}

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

  const [plans, rList, fzList, fmList, vList] = await Promise.all([
    api.getMealPlans(startStr, endStr),
    api.getRecipes(),
    api.getFreezerItems(),
    api.getFamilyMembers(),
    api.getVisitors(startStr, endStr),
  ])

  mealPlans.value = plans
  recipes.value = rList
  freezerItems.value = fzList.filter(f => f.quantity > 0)
  familyMembers.value = fmList
  dailyVisitors.value = vList
}

function getSlotPlans(dateStr: string, slotType: string): MealPlan[] {
  return mealPlans.value.filter(p => p.plan_date === dateStr && p.meal_type === slotType)
}

function getDayVisitor(dateStr: string): DailyVisitor | undefined {
  return dailyVisitors.value.find(v => v.visit_date === dateStr)
}

function getVisitorTotal(v: DailyVisitor): number {
  return (v.adult_visitors || 0) + (v.child_visitors || 0) + (v.baby_visitors || 0)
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

function openAssignModal(dateStr: string, slotType: string) {
  targetSlot.value = { dateStr, slotType }
  targetAudience.value = 'all'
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
    target_audience: targetAudience.value,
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

function openVisitorModal(dateStr: string) {
  activeVisitorDate.value = dateStr
  const existing = getDayVisitor(dateStr)
  if (existing) {
    visitorForm.value = {
      adult_visitors: existing.adult_visitors,
      child_visitors: existing.child_visitors,
      baby_visitors: existing.baby_visitors,
      notes: existing.notes || '',
    }
  } else {
    visitorForm.value = {
      adult_visitors: 0,
      child_visitors: 0,
      baby_visitors: 0,
      notes: '',
    }
  }
  isVisitorModalOpen.value = true
}

async function saveVisitors() {
  if (!activeVisitorDate.value) return
  await api.saveVisitor({
    visit_date: activeVisitorDate.value,
    adult_visitors: visitorForm.value.adult_visitors,
    child_visitors: visitorForm.value.child_visitors,
    baby_visitors: visitorForm.value.baby_visitors,
    notes: visitorForm.value.notes,
  })
  isVisitorModalOpen.value = false
  await loadPlannerData()
}

async function clearVisitors() {
  const existing = getDayVisitor(activeVisitorDate.value)
  if (existing) {
    await api.deleteVisitor(existing.id)
    isVisitorModalOpen.value = false
    await loadPlannerData()
  }
}

function openReviewModal(plan: MealPlan) {
  activeReviewPlan.value = plan
  isReviewModalOpen.value = true
}
</script>
