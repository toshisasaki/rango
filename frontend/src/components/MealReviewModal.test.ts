import { mount } from '@vue/test-utils'
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { api } from '@/api/client'
import { i18n } from '@/i18n'
import MealReviewModal from './MealReviewModal.vue'
import type { MealPlan } from '@/api/types'

const samplePlan: MealPlan = {
  id: 10,
  plan_date: '2026-07-27',
  meal_type: 'dinner',
  target_audience: 'all',
  recipe_id: 1,
  is_freezer_meal: false,
  status: 'planned',
  recipe: {
    id: 1,
    title: 'Pasta',
    prep_time_min: 10,
    cook_time_min: 15,
    created_at: '2026-07-01T00:00:00Z',
    tags: [],
    recipe_ingredients: [
      {
        id: 1,
        ingredient_id: 101,
        display_amount: '200g',
        ingredient: { id: 101, name: 'Spaghetti', category: 'Dry Goods & Pantry' },
      },
      {
        id: 2,
        ingredient_id: 102,
        display_amount: '1 tbsp',
        ingredient: { id: 102, name: 'Olive Oil', category: 'Dry Goods & Pantry' },
      },
    ],
  },
}

describe('MealReviewModal', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
  })

  it('defaults depleting ingredients to unchecked and submits only checked ones', async () => {
    const createSpy = vi.spyOn(api, 'createMealReview').mockResolvedValue({
      id: 1,
      meal_plan_id: 10,
      review_date: '2026-07-27T20:00:00Z',
      outcome: 'cooked',
      extra_portions_frozen: 0,
    })

    const wrapper = mount(MealReviewModal, {
      props: { isOpen: true, plan: samplePlan },
      global: {
        plugins: [i18n],
        stubs: { Teleport: true },
      },
    })

    const checkboxes = wrapper.findAll('input[type="checkbox"]')
    expect(checkboxes).toHaveLength(2)
    expect((checkboxes[0].element as HTMLInputElement).checked).toBe(false)
    expect((checkboxes[1].element as HTMLInputElement).checked).toBe(false)

    // Check only the first ingredient
    await checkboxes[0].setValue(true)

    const submitBtn = wrapper
      .findAll('button')
      .find((b) => b.classes().includes('bg-emerald-500'))
    expect(submitBtn).toBeDefined()
    await submitBtn!.trigger('click')

    expect(createSpy).toHaveBeenCalledWith({
      meal_plan_id: 10,
      outcome: 'cooked',
      notes: undefined,
      depleting_ingredient_ids: [101],
      extra_portions_frozen: 0,
    })
  })
})
