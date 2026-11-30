from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

NonEmptyStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
InventoryStatus = Literal["in_stock", "running_low", "out_of_stock"]
MealType = Literal["breakfast", "lunch", "dinner", "snack"]
TargetAudience = Literal["all", "adult", "child", "baby"]
MemberType = Literal["adult", "child", "baby"]
ReviewOutcome = Literal["cooked", "freezer", "takeout", "leftovers", "skipped"]
GrocerySource = Literal["recipe", "manual", "staple"]


# Stores
class StoreBase(BaseModel):
    name: NonEmptyStr
    icon: str = "🛒"
    is_default: bool = False


class StoreCreate(StoreBase):
    pass


class StoreUpdate(BaseModel):
    name: NonEmptyStr | None = None
    icon: str | None = None
    is_default: bool | None = None


class StoreOut(StoreBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


# Store Staples
class StoreStapleCreate(BaseModel):
    store_id: int
    item_name: NonEmptyStr
    category: NonEmptyStr = "General"


class StoreStapleOut(StoreStapleCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


# Ingredients
class IngredientBase(BaseModel):
    name: NonEmptyStr
    category: NonEmptyStr = "Other"
    default_store_id: int | None = None


class IngredientCreate(IngredientBase):
    pass


class IngredientUpdate(BaseModel):
    name: NonEmptyStr | None = None
    category: NonEmptyStr | None = None
    default_store_id: int | None = None


class IngredientOut(IngredientBase):
    id: int
    default_store: StoreOut | None = None

    model_config = ConfigDict(from_attributes=True)


# Tags
class TagBase(BaseModel):
    name: NonEmptyStr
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
    title: NonEmptyStr
    description: str | None = None
    prep_time_min: int = Field(default=0, ge=0)
    cook_time_min: int = Field(default=0, ge=0)
    instructions: str | None = None
    image_path: str | None = None


class RecipeCreate(RecipeBase):
    tag_ids: list[int] = []
    ingredients: list[RecipeIngredientCreate] = []


class RecipeUpdate(BaseModel):
    title: NonEmptyStr | None = None
    description: str | None = None
    prep_time_min: int | None = Field(default=None, ge=0)
    cook_time_min: int | None = Field(default=None, ge=0)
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
    status: InventoryStatus


class BulkAuditItem(BaseModel):
    ingredient_id: int
    status: InventoryStatus


class BulkAuditRequest(BaseModel):
    items: list[BulkAuditItem]


class InventoryOut(BaseModel):
    id: int
    ingredient_id: int
    status: str
    updated_at: datetime
    ingredient: IngredientOut | None = None

    model_config = ConfigDict(from_attributes=True)


# Freezer Inventory
class FreezerCreate(BaseModel):
    name: NonEmptyStr
    recipe_id: int | None = None
    quantity: int = Field(default=1, ge=1)
    date_frozen: date | None = None


class FreezerUpdate(BaseModel):
    name: NonEmptyStr | None = None
    quantity: int | None = Field(default=None, ge=1)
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
    meal_type: MealType
    target_audience: TargetAudience = "all"
    recipe_id: int | None = None
    freezer_item_id: int | None = None
    is_freezer_meal: bool = False

    @model_validator(mode="after")
    def check_meal_assignment(self):
        if not self.is_freezer_meal and self.recipe_id is None and self.freezer_item_id is None:
            raise ValueError("Either recipe_id, freezer_item_id, or is_freezer_meal must be set")
        return self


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
    outcome: ReviewOutcome
    notes: str | None = None
    depleting_ingredient_ids: list[int] = []
    extra_portions_frozen: int = Field(default=0, ge=0)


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
    item_name: NonEmptyStr
    category: NonEmptyStr = "Other"
    source: GrocerySource = "manual"
    recipe_id: int | None = None


class GroceryItemUpdate(BaseModel):
    is_checked: bool | None = None
    item_name: NonEmptyStr | None = None
    category: NonEmptyStr | None = None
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

    @model_validator(mode="after")
    def validate_date_range(self):
        if self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date")
        return self


# Family Members
class FamilyMemberBase(BaseModel):
    name: NonEmptyStr
    member_type: MemberType = "adult"
    daily_meals_count: int = Field(default=3, ge=1, le=10)
    notes: str | None = None


class FamilyMemberCreate(FamilyMemberBase):
    pass


class FamilyMemberUpdate(BaseModel):
    name: NonEmptyStr | None = None
    member_type: MemberType | None = None
    daily_meals_count: int | None = Field(default=None, ge=1, le=10)
    notes: str | None = None


class FamilyMemberOut(FamilyMemberBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


# Daily Visitors / Guests
class DailyVisitorBase(BaseModel):
    visit_date: date
    adult_visitors: int = Field(default=0, ge=0)
    child_visitors: int = Field(default=0, ge=0)
    baby_visitors: int = Field(default=0, ge=0)
    notes: str | None = None


class DailyVisitorCreate(DailyVisitorBase):
    pass


class DailyVisitorUpdate(BaseModel):
    adult_visitors: int | None = Field(default=None, ge=0)
    child_visitors: int | None = Field(default=None, ge=0)
    baby_visitors: int | None = Field(default=None, ge=0)
    notes: str | None = None


class DailyVisitorOut(DailyVisitorBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
