<template>
  <BaseModal
    :is-open="isOpen"
    :title="t('review.title')"
    :subtitle="plan ? `${plan.plan_date} • ${t(`planner.${plan.meal_type}`).toUpperCase()}` : ''"
    size="lg"
    @close="close"
  >
    <div class="space-y-5">
      <!-- Meal Target Card -->
      <div class="p-4 rounded-xl bg-slate-800/50 border border-slate-700/50 flex items-center justify-between gap-3">
        <div>
          <span class="text-xs font-semibold uppercase tracking-wider text-emerald-400">
            {{ plan?.is_freezer_meal ? t('review.freezerMeal') : t('review.plannedRecipe') }}
          </span>
          <h3 class="font-semibold text-slate-100 text-base">
            {{ plan?.recipe?.title || plan?.freezer_item?.name || t('review.scheduledMeal') }}
          </h3>
        </div>
        <div class="w-10 h-10 rounded-xl bg-slate-900 border border-slate-700 flex items-center justify-center text-emerald-400 shrink-0">
          <Snowflake v-if="plan?.is_freezer_meal" class="w-5 h-5" />
          <ChefHat v-else class="w-5 h-5" />
        </div>
      </div>

      <!-- Outcome Buttons -->
      <div class="space-y-2">
        <label class="text-xs font-semibold text-slate-400 uppercase tracking-wider">{{ t('review.question') }}</label>
        <div class="grid grid-cols-2 sm:grid-cols-3 gap-2">
          <button
            v-for="opt in outcomes"
            :key="opt.value"
            @click="selectedOutcome = opt.value"
            type="button"
            class="p-3 rounded-xl border flex flex-col items-center gap-1.5 text-xs font-medium transition-all"
            :class="[
              selectedOutcome === opt.value
                ? 'bg-emerald-500/20 border-emerald-500 text-emerald-300 shadow-md shadow-emerald-500/10'
                : 'bg-slate-800/40 border-slate-800 text-slate-400 hover:bg-slate-800 hover:text-slate-200',
            ]"
          >
            <component :is="opt.icon" class="w-5 h-5" />
            <span>{{ t(`review.outcomes.${opt.value}`) }}</span>
          </button>
        </div>
      </div>

      <!-- Cooked Depleting Ingredients checklist (unchecked by default) -->
      <div v-if="selectedOutcome === 'cooked' && plan?.recipe?.recipe_ingredients?.length" class="space-y-2">
        <div class="flex items-center justify-between gap-2">
          <label class="text-xs font-semibold text-slate-400 uppercase tracking-wider">
            {{ t('review.depletedLabel') }}
          </label>
          <div class="flex items-center gap-2 shrink-0">
            <button
              type="button"
              @click="selectAllIngredients"
              class="text-[11px] text-emerald-400 hover:underline font-medium"
            >
              {{ t('review.selectAll') }}
            </button>
            <button
              type="button"
              @click="depletingIds = []"
              class="text-[11px] text-slate-400 hover:text-slate-200 font-medium"
            >
              {{ t('review.clearAll') }}
            </button>
          </div>
        </div>
        <div class="max-h-36 overflow-y-auto space-y-1 pr-1">
          <label
            v-for="ri in plan.recipe.recipe_ingredients"
            :key="ri.ingredient_id"
            class="flex items-center justify-between p-2 rounded-lg bg-slate-800/30 hover:bg-slate-800/60 cursor-pointer border border-slate-800/50"
          >
            <div class="flex items-center gap-2">
              <input
                type="checkbox"
                :value="ri.ingredient_id"
                v-model="depletingIds"
                class="accent-emerald-500 w-4 h-4 rounded"
              />
              <span class="text-sm font-medium text-slate-200">{{ ri.ingredient?.name }}</span>
            </div>
            <span class="text-xs text-slate-400">{{ ri.display_amount }}</span>
          </label>
        </div>
      </div>

      <!-- Cook Extra Portions counter -->
      <div v-if="selectedOutcome === 'cooked'" class="flex items-center justify-between p-3 rounded-xl bg-slate-800/40 border border-slate-800">
        <div>
          <h4 class="text-sm font-medium text-slate-200">{{ t('review.freezeExtraQuestion') }}</h4>
          <p class="text-xs text-slate-400">{{ t('review.freezeExtraHelp') }}</p>
        </div>
        <div class="flex items-center gap-3">
          <button
            type="button"
            @click="extraPortions = Math.max(0, extraPortions - 1)"
            class="w-8 h-8 rounded-lg bg-slate-800 text-slate-300 font-bold hover:bg-slate-700 flex items-center justify-center"
            :aria-label="t('common.delete')"
          >
            <Minus class="w-4 h-4" />
          </button>
          <span class="font-bold text-emerald-400 text-lg w-5 text-center">{{ extraPortions }}</span>
          <button
            type="button"
            @click="extraPortions++"
            class="w-8 h-8 rounded-lg bg-slate-800 text-slate-300 font-bold hover:bg-slate-700 flex items-center justify-center"
            :aria-label="t('review.freezeExtraQuestion')"
          >
            <Plus class="w-4 h-4" />
          </button>
        </div>
      </div>

      <!-- Notes Input -->
      <div class="space-y-1">
        <label class="text-xs font-semibold text-slate-400 uppercase tracking-wider">{{ t('review.notesLabel') }}</label>
        <input
          v-model="notes"
          type="text"
          :placeholder="t('review.notesPlaceholder')"
          class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
        />
      </div>
    </div>

    <template #footer>
      <button
        type="button"
        @click="close"
        class="px-4 py-2 rounded-xl text-sm font-medium text-slate-400 hover:text-slate-200 bg-slate-800/50"
      >
        {{ t('review.cancel') }}
      </button>
      <button
        type="button"
        @click="submit"
        :disabled="isSubmitting"
        class="px-5 py-2 rounded-xl text-sm font-semibold bg-emerald-500 hover:bg-emerald-400 text-slate-950 shadow-lg shadow-emerald-500/20 disabled:opacity-50"
      >
        {{ isSubmitting ? t('review.submitting') : t('review.submit') }}
      </button>
    </template>
  </BaseModal>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import {
  ChefHat,
  Flame,
  Minus,
  Plus,
  SkipForward,
  Snowflake,
  Truck,
  Utensils,
} from 'lucide-vue-next'
import type { MealPlan } from '@/api/types'
import { api } from '@/api/client'
import BaseModal from '@/components/BaseModal.vue'
import { useToast } from '@/composables/useToast'

const { t } = useI18n()
const toast = useToast()

const props = defineProps<{
  isOpen: boolean
  plan: MealPlan | null
}>()

const emit = defineEmits<{
  close: []
  reviewed: []
}>()

const selectedOutcome = ref<'cooked' | 'freezer' | 'takeout' | 'leftovers' | 'skipped'>('cooked')
const depletingIds = ref<number[]>([])
const extraPortions = ref(0)
const notes = ref('')
const isSubmitting = ref(false)

const outcomes = [
  { value: 'cooked', icon: Flame },
  { value: 'freezer', icon: Snowflake },
  { value: 'takeout', icon: Truck },
  { value: 'leftovers', icon: Utensils },
  { value: 'skipped', icon: SkipForward },
] as const

watch(
  () => props.plan,
  (newPlan) => {
    if (newPlan) {
      selectedOutcome.value = newPlan.is_freezer_meal ? 'freezer' : 'cooked'
      // Default to empty so staples aren't accidentally marked out_of_stock
      depletingIds.value = []
      extraPortions.value = 0
      notes.value = ''
    }
  },
  { immediate: true },
)

function selectAllIngredients() {
  depletingIds.value =
    props.plan?.recipe?.recipe_ingredients?.map((ri) => ri.ingredient_id) || []
}

function close() {
  emit('close')
}

async function submit() {
  if (!props.plan) return
  isSubmitting.value = true

  try {
    await api.createMealReview({
      meal_plan_id: props.plan.id,
      outcome: selectedOutcome.value,
      notes: notes.value.trim() || undefined,
      depleting_ingredient_ids: selectedOutcome.value === 'cooked' ? depletingIds.value : [],
      extra_portions_frozen: selectedOutcome.value === 'cooked' ? extraPortions.value : 0,
    })
    toast.success(t('review.reviewSaved'))
    emit('reviewed')
    close()
  } catch (err) {
    toast.error(err instanceof Error ? err.message : t('common.errorGeneric'))
  } finally {
    isSubmitting.value = false
  }
}
</script>
