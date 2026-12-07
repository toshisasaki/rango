import type {
  Store,
  StoreStaple,
  Ingredient,
  Tag,
  Recipe,
  InventoryItem,
  FreezerItem,
  MealPlan,
  GroceryItem,
  MealReview,
  FamilyMember,
  DailyVisitor,
  DataTransferPayload,
  DataImportRequest,
  DataImportResult,
} from './types'

const API_BASE = '/api'

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${url}`, {
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
    ...options,
  })

  if (!res.ok) {
    const errorText = await res.text()
    let message = errorText || res.statusText
    try {
      const parsed = JSON.parse(errorText)
      if (typeof parsed?.detail === 'string') {
        message = parsed.detail
      } else if (Array.isArray(parsed?.detail) && parsed.detail[0]?.msg) {
        message = parsed.detail.map((d: { msg: string }) => d.msg).join('; ')
      }
    } catch {
      // Keep raw text fallback
    }
    throw new Error(message || `API Error ${res.status}`)
  }

  if (res.status === 204) {
    return {} as T
  }

  return res.json()
}

export const api = {
  // Stores
  getStores: () => request<Store[]>('/stores'),
  createStore: (data: Partial<Store>) =>
    request<Store>('/stores', { method: 'POST', body: JSON.stringify(data) }),
  updateStore: (id: number, data: Partial<Store>) =>
    request<Store>(`/stores/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteStore: (id: number) => request<void>(`/stores/${id}`, { method: 'DELETE' }),

  // Staples
  getStaples: (storeId?: number) =>
    request<StoreStaple[]>(`/staples${storeId ? `?store_id=${storeId}` : ''}`),
  createStaple: (data: { store_id: number; item_name: string; category?: string }) =>
    request<StoreStaple>('/staples', { method: 'POST', body: JSON.stringify(data) }),
  deleteStaple: (id: number) => request<void>(`/staples/${id}`, { method: 'DELETE' }),

  // Ingredients
  getIngredients: (params?: { category?: string; store_id?: number }) => {
    const query = new URLSearchParams()
    if (params?.category) query.append('category', params.category)
    if (params?.store_id) query.append('store_id', params.store_id.toString())
    return request<Ingredient[]>(`/ingredients?${query.toString()}`)
  },
  createIngredient: (data: Partial<Ingredient>) =>
    request<Ingredient>('/ingredients', { method: 'POST', body: JSON.stringify(data) }),
  updateIngredient: (id: number, data: Partial<Ingredient>) =>
    request<Ingredient>(`/ingredients/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteIngredient: (id: number) => request<void>(`/ingredients/${id}`, { method: 'DELETE' }),

  // Tags
  getTags: () => request<Tag[]>('/tags'),
  createTag: (data: { name: string; is_category_tag?: boolean }) =>
    request<Tag>('/tags', { method: 'POST', body: JSON.stringify(data) }),
  deleteTag: (id: number) => request<void>(`/tags/${id}`, { method: 'DELETE' }),

  // Recipes
  getRecipes: (params?: { tag_id?: number; search?: string }) => {
    const query = new URLSearchParams()
    if (params?.tag_id) query.append('tag_id', params.tag_id.toString())
    if (params?.search) query.append('search', params.search)
    return request<Recipe[]>(`/recipes?${query.toString()}`)
  },
  getRecipe: (id: number) => request<Recipe>(`/recipes/${id}`),
  createRecipe: (data: {
    title: string
    description?: string
    prep_time_min?: number
    cook_time_min?: number
    instructions?: string
    image_path?: string
    tag_ids?: number[]
    ingredients?: { ingredient_id: number; display_amount?: string }[]
  }) => request<Recipe>('/recipes', { method: 'POST', body: JSON.stringify(data) }),
  updateRecipe: (id: number, data: Partial<Recipe> & { tag_ids?: number[]; ingredients?: { ingredient_id: number; display_amount?: string }[] }) =>
    request<Recipe>(`/recipes/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteRecipe: (id: number) => request<void>(`/recipes/${id}`, { method: 'DELETE' }),

  // Inventory
  getInventory: (status?: string) =>
    request<InventoryItem[]>(`/inventory${status ? `?status=${status}` : ''}`),
  updateInventoryStatus: (id: number, status: 'in_stock' | 'running_low' | 'out_of_stock') =>
    request<InventoryItem>(`/inventory/${id}`, {
      method: 'PATCH',
      body: JSON.stringify({ status }),
    }),
  bulkAuditInventory: (items: { ingredient_id: number; status: string }[]) =>
    request<InventoryItem[]>('/inventory/bulk-audit', {
      method: 'POST',
      body: JSON.stringify({ items }),
    }),

  // Freezer
  getFreezerItems: () => request<FreezerItem[]>('/freezer'),
  createFreezerItem: (data: Partial<FreezerItem>) =>
    request<FreezerItem>('/freezer', { method: 'POST', body: JSON.stringify(data) }),
  updateFreezerItem: (id: number, data: Partial<FreezerItem>) =>
    request<FreezerItem>(`/freezer/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteFreezerItem: (id: number) => request<void>(`/freezer/${id}`, { method: 'DELETE' }),

  // Meal Plans
  getMealPlans: (startDate?: string, endDate?: string) => {
    const query = new URLSearchParams()
    if (startDate) query.append('start_date', startDate)
    if (endDate) query.append('end_date', endDate)
    return request<MealPlan[]>(`/meal-plans?${query.toString()}`)
  },
  saveMealPlan: (data: {
    plan_date: string
    meal_type: string
    target_audience?: 'all' | 'adult' | 'child' | 'baby'
    recipe_id?: number | null
    freezer_item_id?: number | null
    is_freezer_meal?: boolean
  }) => request<MealPlan>('/meal-plans', { method: 'POST', body: JSON.stringify(data) }),
  deleteMealPlan: (id: number) => request<void>(`/meal-plans/${id}`, { method: 'DELETE' }),

  // Grocery List
  getGroceryItems: (storeId?: number, isChecked?: boolean) => {
    const query = new URLSearchParams()
    if (storeId) query.append('store_id', storeId.toString())
    if (isChecked !== undefined) query.append('is_checked', isChecked.toString())
    return request<GroceryItem[]>(`/grocery?${query.toString()}`)
  },
  addGroceryItem: (data: Partial<GroceryItem>) =>
    request<GroceryItem>('/grocery', { method: 'POST', body: JSON.stringify(data) }),
  updateGroceryItem: (id: number, data: Partial<GroceryItem>) =>
    request<GroceryItem>(`/grocery/${id}`, { method: 'PATCH', body: JSON.stringify(data) }),
  deleteGroceryItem: (id: number) => request<void>(`/grocery/${id}`, { method: 'DELETE' }),
  clearCheckedGrocery: (restockPantry = false) =>
    request<void>(`/grocery/clear-checked?restock_pantry=${restockPantry}`, { method: 'DELETE' }),
  generateGroceryList: (startDate: string, endDate: string) =>
    request<GroceryItem[]>('/grocery/generate', {
      method: 'POST',
      body: JSON.stringify({ start_date: startDate, end_date: endDate }),
    }),

  // Meal Reviews
  createMealReview: (data: {
    meal_plan_id: number
    outcome: 'cooked' | 'freezer' | 'takeout' | 'leftovers' | 'skipped'
    notes?: string
    depleting_ingredient_ids?: number[]
    extra_portions_frozen?: number
  }) => request<MealReview>('/reviews', { method: 'POST', body: JSON.stringify(data) }),
  getMealReviews: () => request<MealReview[]>('/reviews'),

  // Family Members
  getFamilyMembers: () => request<FamilyMember[]>('/family-members'),
  createFamilyMember: (data: Partial<FamilyMember>) =>
    request<FamilyMember>('/family-members', { method: 'POST', body: JSON.stringify(data) }),
  updateFamilyMember: (id: number, data: Partial<FamilyMember>) =>
    request<FamilyMember>(`/family-members/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteFamilyMember: (id: number) => request<void>(`/family-members/${id}`, { method: 'DELETE' }),

  // Visitors / Guests
  getVisitors: (startDate?: string, endDate?: string) => {
    const query = new URLSearchParams()
    if (startDate) query.append('start_date', startDate)
    if (endDate) query.append('end_date', endDate)
    return request<DailyVisitor[]>(`/visitors?${query.toString()}`)
  },
  saveVisitor: (data: Partial<DailyVisitor>) =>
    request<DailyVisitor>('/visitors', { method: 'POST', body: JSON.stringify(data) }),
  deleteVisitor: (id: number) => request<void>(`/visitors/${id}`, { method: 'DELETE' }),

  // Data Import / Export
  exportData: () => request<DataTransferPayload>('/data/export'),
  getDataTemplate: () => request<DataTransferPayload>('/data/template'),
  importData: (payload: DataImportRequest) =>
    request<DataImportResult>('/data/import', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
}
