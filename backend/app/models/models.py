import datetime

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Table,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import relationship

from app.database import Base

recipe_tags = Table(
    "recipe_tags",
    Base.metadata,
    Column("recipe_id", Integer, ForeignKey("recipes.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)


class Store(Base):
    __tablename__ = "stores"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    icon = Column(String, default="🛒")
    is_default = Column(Boolean, default=False)

    ingredients = relationship("Ingredient", back_populates="default_store")
    staples = relationship("StoreStaple", back_populates="store", cascade="all, delete-orphan")
    grocery_items = relationship("GroceryItem", back_populates="store", cascade="all, delete-orphan")


class Ingredient(Base):
    __tablename__ = "ingredients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    category = Column(String, nullable=False, default="Other")
    default_store_id = Column(Integer, ForeignKey("stores.id", ondelete="SET NULL"), nullable=True)

    default_store = relationship("Store", back_populates="ingredients")
    inventory = relationship("Inventory", back_populates="ingredient", uselist=False, cascade="all, delete-orphan")
    recipe_ingredients = relationship("RecipeIngredient", back_populates="ingredient", cascade="all, delete-orphan")


class Inventory(Base):
    __tablename__ = "inventory"

    id = Column(Integer, primary_key=True, index=True)
    ingredient_id = Column(Integer, ForeignKey("ingredients.id", ondelete="CASCADE"), unique=True, nullable=False)
    status = Column(String, nullable=False, default="in_stock", index=True)  # in_stock, running_low, out_of_stock
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    ingredient = relationship("Ingredient", back_populates="inventory")


class StoreStaple(Base):
    __tablename__ = "store_staples"

    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False)
    item_name = Column(String, nullable=False)
    category = Column(String, nullable=False, default="General")

    __table_args__ = (UniqueConstraint("store_id", "item_name", name="uix_store_staple"),)

    store = relationship("Store", back_populates="staples")


class Recipe(Base):
    __tablename__ = "recipes"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    prep_time_min = Column(Integer, default=0)
    cook_time_min = Column(Integer, default=0)
    instructions = Column(Text, nullable=True)
    image_path = Column(String, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    tags = relationship("Tag", secondary=recipe_tags, back_populates="recipes")
    recipe_ingredients = relationship("RecipeIngredient", back_populates="recipe", cascade="all, delete-orphan")


class Tag(Base):
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    is_category_tag = Column(Boolean, default=False)

    recipes = relationship("Recipe", secondary=recipe_tags, back_populates="tags")


class RecipeIngredient(Base):
    __tablename__ = "recipe_ingredients"

    id = Column(Integer, primary_key=True, index=True)
    recipe_id = Column(Integer, ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False, index=True)
    ingredient_id = Column(Integer, ForeignKey("ingredients.id", ondelete="CASCADE"), nullable=False, index=True)
    display_amount = Column(String, nullable=True)

    recipe = relationship("Recipe", back_populates="recipe_ingredients")
    ingredient = relationship("Ingredient", back_populates="recipe_ingredients")


class FreezerInventory(Base):
    __tablename__ = "freezer_inventory"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    recipe_id = Column(Integer, ForeignKey("recipes.id", ondelete="SET NULL"), nullable=True)
    quantity = Column(Integer, nullable=False, default=1)
    date_frozen = Column(Date, nullable=False, default=datetime.date.today)

    recipe = relationship("Recipe")


class MealPlan(Base):
    __tablename__ = "meal_plans"

    id = Column(Integer, primary_key=True, index=True)
    plan_date = Column(Date, nullable=False, index=True)
    meal_type = Column(String, nullable=False)  # breakfast, lunch, dinner, snack
    target_audience = Column(String, nullable=False, default="all")  # all, adult, child, baby
    recipe_id = Column(Integer, ForeignKey("recipes.id", ondelete="SET NULL"), nullable=True)
    freezer_item_id = Column(Integer, ForeignKey("freezer_inventory.id", ondelete="SET NULL"), nullable=True)
    is_freezer_meal = Column(Boolean, default=False)
    status = Column(String, default="planned")  # planned, reviewed

    __table_args__ = (
        UniqueConstraint("plan_date", "meal_type", "target_audience", name="uix_meal_plan_slot_audience"),
    )

    recipe = relationship("Recipe")
    freezer_item = relationship("FreezerInventory")
    reviews = relationship("MealReview", back_populates="meal_plan", cascade="all, delete-orphan")


class MealReview(Base):
    __tablename__ = "meal_reviews"

    id = Column(Integer, primary_key=True, index=True)
    meal_plan_id = Column(Integer, ForeignKey("meal_plans.id", ondelete="CASCADE"), nullable=False)
    review_date = Column(DateTime, server_default=func.now())
    outcome = Column(String, nullable=False)  # cooked, freezer, takeout, leftovers, skipped
    notes = Column(Text, nullable=True)
    extra_portions_frozen = Column(Integer, default=0)

    meal_plan = relationship("MealPlan", back_populates="reviews")


class GroceryItem(Base):
    __tablename__ = "grocery_list"

    id = Column(Integer, primary_key=True, index=True)
    store_id = Column(Integer, ForeignKey("stores.id", ondelete="CASCADE"), nullable=False, index=True)
    item_name = Column(String, nullable=False)
    category = Column(String, nullable=False, default="Other")
    is_checked = Column(Boolean, default=False, index=True)
    source = Column(String, default="manual")  # recipe, manual, staple
    recipe_id = Column(Integer, ForeignKey("recipes.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    store = relationship("Store", back_populates="grocery_items")
    recipe = relationship("Recipe")


class FamilyMember(Base):
    __tablename__ = "family_members"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    member_type = Column(String, nullable=False, default="adult")  # adult, child, baby
    daily_meals_count = Column(Integer, nullable=False, default=3)
    notes = Column(Text, nullable=True)


class DailyVisitor(Base):
    __tablename__ = "daily_visitors"

    id = Column(Integer, primary_key=True, index=True)
    visit_date = Column(Date, nullable=False, unique=True)
    adult_visitors = Column(Integer, default=0)
    child_visitors = Column(Integer, default=0)
    baby_visitors = Column(Integer, default=0)
    notes = Column(Text, nullable=True)
