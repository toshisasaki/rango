export interface Store {
  id: number
  name: string
  icon: string
  is_default: boolean
}

export interface StoreStaple {
  id: number
  store_id: number
  item_name: string
  category: string
}

export interface Ingredient {
  id: number
  name: string
  category: string
  default_store_id?: number | null
  default_store?: Store | null
}

export interface Tag {
  id: number
  name: string
  is_category_tag: boolean
}

export interface RecipeIngredient {
  id?: number
  ingredient_id: number
  display_amount?: string | null
  ingredient?: Ingredient | null
}

export interface Recipe {
  id: number
  title: string
  description?: string | null
  prep_time_min: number
  cook_time_min: number
  instructions?: string | null
  image_path?: string | null
  created_at: string
  tags: Tag[]
  recipe_ingredients: RecipeIngredient[]
}

export interface InventoryItem {
  id: number
  ingredient_id: number
  status: 'in_stock' | 'running_low' | 'out_of_stock'
  updated_at: string
  ingredient?: Ingredient | null
}

export interface FreezerItem {
  id: number
  name: string
  recipe_id?: number | null
  quantity: number
  date_frozen: string
}

export interface MealPlan {
  id: number
  plan_date: string
  meal_type: string
  target_audience: 'all' | 'adult' | 'child' | 'baby'
  recipe_id?: number | null
  freezer_item_id?: number | null
  is_freezer_meal: boolean
  status: 'planned' | 'reviewed'
  recipe?: Recipe | null
  freezer_item?: FreezerItem | null
}

export interface GroceryItem {
  id: number
  store_id: number
  item_name: string
  category: string
  is_checked: boolean
  source: 'recipe' | 'manual' | 'staple'
  recipe_id?: number | null
  created_at: string
  store?: Store | null
}

export interface MealReview {
  id: number
  meal_plan_id: number
  review_date: string
  outcome: 'cooked' | 'freezer' | 'takeout' | 'leftovers' | 'skipped'
  notes?: string | null
  extra_portions_frozen: number
}

export interface FamilyMember {
  id: number
  name: string
  member_type: 'adult' | 'child' | 'baby'
  daily_meals_count: number
  notes?: string | null
}

export interface DailyVisitor {
  id: number
  visit_date: string
  adult_visitors: number
  child_visitors: number
  baby_visitors: number
  notes?: string | null
}
