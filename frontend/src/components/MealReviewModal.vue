<template>
  <div v-if="isOpen" class="fixed inset-0 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4 z-50">
    <div class="bg-slate-900 border border-slate-800 rounded-2xl p-6 max-w-lg w-full shadow-2xl space-y-6">
      <!-- Modal Header -->
      <div class="flex items-center justify-between">
        <div>
          <h2 class="text-xl font-bold text-slate-100">Review Meal Outcome</h2>
          <p class="text-xs text-slate-400 mt-1">
            {{ plan?.plan_date }} • {{ plan?.meal_type.toUpperCase() }}
          </p>
        </div>
        <button @click="close" class="text-slate-400 hover:text-slate-200 text-xl font-bold p-1">✕</button>
      </div>

      <!-- Meal Target Card -->
      <div class="p-4 rounded-xl bg-slate-800/50 border border-slate-700/50 flex items-center justify-between">
        <div>
          <span class="text-xs font-semibold uppercase tracking-wider text-emerald-400">
            {{ plan?.is_freezer_meal ? 'Freezer Meal' : 'Planned Recipe' }}
          </span>
          <h3 class="font-semibold text-slate-100 text-base">
            {{ plan?.recipe?.title || plan?.freezer_item?.name || 'Scheduled Meal' }}
          </h3>
        </div>
        <span class="text-2xl">{{ plan?.is_freezer_meal ? '🧊' : '🍲' }}</span>
      </div>

      <!-- Outcome Buttons -->
      <div class="space-y-2">
        <label class="text-xs font-semibold text-slate-400 uppercase tracking-wider">How did this meal turn out?</label>
        <div class="grid grid-cols-2 sm:grid-cols-3 gap-2">
          <button
            v-for="opt in outcomes"
            :key="opt.value"
            @click="selectedOutcome = opt.value"
            type="button"
            class="p-3 rounded-xl border flex flex-col items-center gap-1 text-xs font-medium transition-all"
            :class="[
              selectedOutcome === opt.value
                ? 'bg-emerald-500/20 border-emerald-500 text-emerald-300 shadow-md shadow-emerald-500/10'
                : 'bg-slate-800/40 border-slate-800 text-slate-400 hover:bg-slate-800 hover:text-slate-200'
            ]"
          >
            <span class="text-xl">{{ opt.icon }}</span>
            <span>{{ opt.label }}</span>
          </button>
        </div>
      </div>

      <!-- Cooked Depleting Ingredients checklist -->
      <div v-if="selectedOutcome === 'cooked' && plan?.recipe?.recipe_ingredients?.length" class="space-y-2">
        <label class="text-xs font-semibold text-slate-400 uppercase tracking-wider">
          Depleted Ingredients (will set status to <span class="text-amber-400">out_of_stock</span> and queue for shopping list)
        </label>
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
          <h4 class="text-sm font-medium text-slate-200">Freeze Extra Portions?</h4>
          <p class="text-xs text-slate-400">Automatically adds leftovers to freezer stock</p>
        </div>
        <div class="flex items-center gap-3">
          <button
            @click="extraPortions = Math.max(0, extraPortions - 1)"
            class="w-8 h-8 rounded-lg bg-slate-800 text-slate-300 font-bold hover:bg-slate-700"
          >-</button>
          <span class="font-bold text-emerald-400 text-lg w-4 text-center">{{ extraPortions }}</span>
          <button
            @click="extraPortions++"
            class="w-8 h-8 rounded-lg bg-slate-800 text-slate-300 font-bold hover:bg-slate-700"
          >+</button>
        </div>
      </div>

      <!-- Notes Input -->
      <div class="space-y-1">
        <label class="text-xs font-semibold text-slate-400 uppercase tracking-wider">Notes (Optional)</label>
        <input
          v-model="notes"
          type="text"
          placeholder="e.g. Baby loved it, added extra carrots"
          class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:border-emerald-500"
        />
      </div>

      <!-- Actions -->
      <div class="flex justify-end gap-3 pt-2">
        <button
          @click="close"
          class="px-4 py-2 rounded-xl text-sm font-medium text-slate-400 hover:text-slate-200 bg-slate-800/50"
        >
          Cancel
        </button>
        <button
          @click="submit"
          :disabled="isSubmitting"
          class="px-5 py-2 rounded-xl text-sm font-semibold bg-emerald-500 hover:bg-emerald-400 text-slate-950 shadow-lg shadow-emerald-500/20 disabled:opacity-50"
        >
          {{ isSubmitting ? 'Submitting...' : 'Complete Review' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import type { MealPlan } from '@/api/types'
import { api } from '@/api/client'

const props = defineProps<{
  isOpen: boolean
  plan: MealPlan | null
}>()

const emit = defineEmits(['close', 'reviewed'])

const selectedOutcome = ref<'cooked' | 'freezer' | 'takeout' | 'leftovers' | 'skipped'>('cooked')
const depletingIds = ref<number[]>([])
const extraPortions = ref(0)
const notes = ref('')
const isSubmitting = ref(false)

const outcomes = [
  { value: 'cooked', label: 'Cooked Planned', icon: '🍳' },
  { value: 'freezer', label: 'Ate Frozen', icon: '🧊' },
  { value: 'takeout', label: 'Takeout / Delivery', icon: '🍕' },
  { value: 'leftovers', label: 'Leftovers', icon: '🥡' },
  { value: 'skipped', label: 'Skipped', icon: '⏭️' },
] as const

watch(() => props.plan, (newPlan) => {
  if (newPlan) {
    if (newPlan.is_freezer_meal) {
      selectedOutcome.value = 'freezer'
    } else {
      selectedOutcome.value = 'cooked'
    }
    depletingIds.value = newPlan.recipe?.recipe_ingredients?.map(ri => ri.ingredient_id) || []
    extraPortions.value = 0
    notes.value = ''
  }
})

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
      notes: notes.value || undefined,
      depleting_ingredient_ids: selectedOutcome.value === 'cooked' ? depletingIds.value : [],
      extra_portions_frozen: selectedOutcome.value === 'cooked' ? extraPortions.value : 0,
    })
    emit('reviewed')
    close()
  } catch (err) {
    alert(err instanceof Error ? err.message : 'Failed to submit review')
  } finally {
    isSubmitting.value = false
  }
}
</script>
