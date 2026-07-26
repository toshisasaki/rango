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
