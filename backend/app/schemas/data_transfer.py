from datetime import date
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.schemas import InventoryStatus, MemberType, NonEmptyStr

ImportConflictStrategy = Literal["skip", "update"]


class StoreTransfer(BaseModel):
    name: NonEmptyStr
    icon: str = "🛒"
    is_default: bool = False


class StapleTransfer(BaseModel):
    store: NonEmptyStr
    item_name: NonEmptyStr
    category: NonEmptyStr = "Other"


class FamilyMemberTransfer(BaseModel):
    name: NonEmptyStr
    member_type: MemberType = "adult"
    daily_meals_count: int = Field(default=3, ge=1, le=10)
    notes: str | None = None


class TagTransfer(BaseModel):
    name: NonEmptyStr
    is_category_tag: bool = False


class PantryItemTransfer(BaseModel):
    name: NonEmptyStr
    category: NonEmptyStr = "Other"
    status: InventoryStatus = "in_stock"
    default_store: NonEmptyStr | None = None


class RecipeIngredientTransfer(BaseModel):
    name: NonEmptyStr
    display_amount: str | None = None
    category: NonEmptyStr | None = None
    default_store: NonEmptyStr | None = None


class RecipeTransfer(BaseModel):
    title: NonEmptyStr
    description: str | None = None
    prep_time_min: int = Field(default=0, ge=0)
    cook_time_min: int = Field(default=0, ge=0)
    instructions: str | None = None
    image_path: str | None = None
    tags: list[NonEmptyStr] = Field(default_factory=list)
    ingredients: list[RecipeIngredientTransfer] = Field(default_factory=list)


class FreezerItemTransfer(BaseModel):
    name: NonEmptyStr
    quantity: int = Field(default=1, ge=1)
    date_frozen: date | None = None
    recipe: NonEmptyStr | None = None


class DataTransferPayload(BaseModel):
    schema_version: Literal[1] = 1
    stores: list[StoreTransfer] = Field(default_factory=list)
    staples: list[StapleTransfer] = Field(default_factory=list)
    family_members: list[FamilyMemberTransfer] = Field(default_factory=list)
    tags: list[TagTransfer] = Field(default_factory=list)
    pantry: list[PantryItemTransfer] = Field(default_factory=list)
    recipes: list[RecipeTransfer] = Field(default_factory=list)
    freezer: list[FreezerItemTransfer] = Field(default_factory=list)


class DataImportRequest(BaseModel):
    data: DataTransferPayload
    on_conflict: ImportConflictStrategy = "skip"
    missing_ingredient_status: InventoryStatus = "out_of_stock"
    dry_run: bool = False


class EntityImportCounts(BaseModel):
    created: int = 0
    updated: int = 0
    skipped: int = 0


class DataImportResult(BaseModel):
    dry_run: bool
    stores: EntityImportCounts = Field(default_factory=EntityImportCounts)
    staples: EntityImportCounts = Field(default_factory=EntityImportCounts)
    family_members: EntityImportCounts = Field(default_factory=EntityImportCounts)
    tags: EntityImportCounts = Field(default_factory=EntityImportCounts)
    pantry: EntityImportCounts = Field(default_factory=EntityImportCounts)
    recipes: EntityImportCounts = Field(default_factory=EntityImportCounts)
    freezer: EntityImportCounts = Field(default_factory=EntityImportCounts)
    warnings: list[str] = Field(default_factory=list)
