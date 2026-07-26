from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


# Stores
class StoreBase(BaseModel):
    name: str
    icon: str = "🛒"
    is_default: bool = False


class StoreCreate(StoreBase):
    pass


class StoreUpdate(BaseModel):
    name: str | None = None
    icon: str | None = None
    is_default: bool | None = None


class StoreOut(StoreBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


# Store Staples
class StoreStapleCreate(BaseModel):
    store_id: int
    item_name: str
    category: str = "General"


class StoreStapleOut(StoreStapleCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


# Ingredients
class IngredientBase(BaseModel):
    name: str
    category: str = "Other"
    default_store_id: int | None = None


class IngredientCreate(IngredientBase):
    pass


class IngredientUpdate(BaseModel):
    name: str | None = None
    category: str | None = None
    default_store_id: int | None = None


class IngredientOut(IngredientBase):
    id: int
    default_store: StoreOut | None = None

    model_config = ConfigDict(from_attributes=True)


# Tags
class TagBase(BaseModel):
    name: str
    is_category_tag: bool = False


class TagCreate(TagBase):
    pass


class TagOut(TagBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


# Recipe Ingredients
class RecipeIngredientCreate(BaseModel):
    ingredient_id: int
    display_amount: str | None = None


class RecipeIngredientOut(BaseModel):
    id: int
    ingredient_id: int
    display_amount: str | None = None
    ingredient: IngredientOut | None = None

    model_config = ConfigDict(from_attributes=True)


# Recipes
class RecipeBase(BaseModel):
    title: str
    description: str | None = None
    prep_time_min: int = 0
    cook_time_min: int = 0
    instructions: str | None = None
    image_path: str | None = None


class RecipeCreate(RecipeBase):
    tag_ids: list[int] = []
    ingredients: list[RecipeIngredientCreate] = []


class RecipeUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    prep_time_min: int | None = None
    cook_time_min: int | None = None
    instructions: str | None = None
    image_path: str | None = None
    tag_ids: list[int] | None = None
    ingredients: list[RecipeIngredientCreate] | None = None


class RecipeOut(RecipeBase):
    id: int
    created_at: datetime
    tags: list[TagOut] = []
    recipe_ingredients: list[RecipeIngredientOut] = []

    model_config = ConfigDict(from_attributes=True)


# Inventory
class InventoryUpdate(BaseModel):
    status: Literal["in_stock", "running_low", "out_of_stock"]


class InventoryOut(BaseModel):
    id: int
    ingredient_id: int
    status: str
    updated_at: datetime
    ingredient: IngredientOut | None = None

    model_config = ConfigDict(from_attributes=True)


# Freezer Inventory
class FreezerCreate(BaseModel):
    name: str
    recipe_id: int | None = None
    quantity: int = 1
    date_frozen: date | None = None


class FreezerUpdate(BaseModel):
    name: str | None = None
    quantity: int | None = None
    date_frozen: date | None = None


class FreezerOut(BaseModel):
    id: int
    name: str
    recipe_id: int | None = None
    quantity: int
    date_frozen: date

    model_config = ConfigDict(from_attributes=True)


# Meal Plans
class MealPlanCreate(BaseModel):
    plan_date: date
    meal_type: str  # breakfast, lunch, dinner, snack
    target_audience: Literal["all", "adult", "child", "baby"] = "all"
    recipe_id: int | None = None
    freezer_item_id: int | None = None
    is_freezer_meal: bool = False


class MealPlanOut(BaseModel):
    id: int
    plan_date: date
    meal_type: str
    target_audience: str
    recipe_id: int | None = None
    freezer_item_id: int | None = None
    is_freezer_meal: bool
    status: str
    recipe: RecipeOut | None = None
    freezer_item: FreezerOut | None = None

    model_config = ConfigDict(from_attributes=True)


# Meal Reviews
class MealReviewCreate(BaseModel):
    meal_plan_id: int
    outcome: Literal["cooked", "freezer", "takeout", "leftovers", "skipped"]
    notes: str | None = None
    depleting_ingredient_ids: list[int] = []
    extra_portions_frozen: int = 0


class MealReviewOut(BaseModel):
    id: int
    meal_plan_id: int
    review_date: datetime
    outcome: str
    notes: str | None = None
    extra_portions_frozen: int

    model_config = ConfigDict(from_attributes=True)


# Grocery Items
class GroceryItemCreate(BaseModel):
    store_id: int
    item_name: str
    category: str = "Other"
    source: Literal["recipe", "manual", "staple"] = "manual"
    recipe_id: int | None = None


class GroceryItemUpdate(BaseModel):
    is_checked: bool | None = None
    item_name: str | None = None
    category: str | None = None
    store_id: int | None = None


class GroceryItemOut(BaseModel):
    id: int
    store_id: int
    item_name: str
    category: str
    is_checked: bool
    source: str
    recipe_id: int | None = None
    created_at: datetime
    store: StoreOut | None = None

    model_config = ConfigDict(from_attributes=True)


class GenerateGroceryRequest(BaseModel):
    start_date: date
    end_date: date


# Family Members
class FamilyMemberBase(BaseModel):
    name: str
    member_type: Literal["adult", "child", "baby"] = "adult"
    daily_meals_count: int = 3
    notes: str | None = None


class FamilyMemberCreate(FamilyMemberBase):
    pass


class FamilyMemberUpdate(BaseModel):
    name: str | None = None
    member_type: Literal["adult", "child", "baby"] | None = None
    daily_meals_count: int | None = None
    notes: str | None = None


class FamilyMemberOut(FamilyMemberBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


# Daily Visitors / Guests
class DailyVisitorBase(BaseModel):
    visit_date: date
    adult_visitors: int = 0
    child_visitors: int = 0
    baby_visitors: int = 0
    notes: str | None = None


class DailyVisitorCreate(DailyVisitorBase):
    pass


class DailyVisitorUpdate(BaseModel):
    adult_visitors: int | None = None
    child_visitors: int | None = None
    baby_visitors: int | None = None
    notes: str | None = None


class DailyVisitorOut(DailyVisitorBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
