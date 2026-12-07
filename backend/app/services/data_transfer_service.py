import datetime

from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.models import (
    FamilyMember,
    FreezerInventory,
    Ingredient,
    Inventory,
    Recipe,
    RecipeIngredient,
    Store,
    StoreStaple,
    Tag,
)
from app.schemas.data_transfer import (
    DataImportRequest,
    DataImportResult,
    DataTransferPayload,
    FamilyMemberTransfer,
    FreezerItemTransfer,
    PantryItemTransfer,
    RecipeIngredientTransfer,
    RecipeTransfer,
    StapleTransfer,
    StoreTransfer,
    TagTransfer,
)

CATEGORY_ALIAS_MAP: dict[str, str] = {
    "produce": "Produce",
    "hortifruti": "Produce",
    "hortifrúti": "Produce",
    "dairy & chilled": "Dairy & Chilled",
    "dairy": "Dairy & Chilled",
    "laticínios": "Dairy & Chilled",
    "laticínios e refrigerados": "Dairy & Chilled",
    "meat & seafood": "Meat & Seafood",
    "meat": "Meat & Seafood",
    "carnes": "Meat & Seafood",
    "carnes e peixes": "Meat & Seafood",
    "bakery": "Bakery",
    "padaria": "Bakery",
    "dry goods & pantry": "Dry Goods & Pantry",
    "dry goods": "Dry Goods & Pantry",
    "pantry": "Dry Goods & Pantry",
    "mercearia": "Dry Goods & Pantry",
    "mercearia e despensa": "Dry Goods & Pantry",
    "frozen": "Frozen",
    "congelados": "Frozen",
    "household & hygiene": "Household & Hygiene",
    "household": "Household & Hygiene",
    "higiene e limpeza": "Household & Hygiene",
    "other": "Other",
    "outros": "Other",
    "general": "Other",
}


def normalize_category(raw: str | None) -> str:
    cleaned = (raw or "").strip()
    if not cleaned:
        return "Other"
    return CATEGORY_ALIAS_MAP.get(cleaned.lower(), cleaned)


def _norm(value: str) -> str:
    return value.strip().lower()


def get_template_payload() -> DataTransferPayload:
    return DataTransferPayload(
        schema_version=1,
        stores=[
            StoreTransfer(name="Supermarket", icon="🛒", is_default=True),
            StoreTransfer(name="Butcher", icon="🥩", is_default=False),
        ],
        staples=[
            StapleTransfer(
                store="Supermarket",
                item_name="Paper Towels",
                category="Household & Hygiene",
            ),
        ],
        family_members=[
            FamilyMemberTransfer(name="Alex", member_type="adult", daily_meals_count=3),
        ],
        tags=[
            TagTransfer(name="Dinner", is_category_tag=True),
            TagTransfer(name="Freezable", is_category_tag=False),
        ],
        pantry=[
            PantryItemTransfer(
                name="Olive Oil",
                category="Dry Goods & Pantry",
                status="in_stock",
                default_store="Supermarket",
            ),
            PantryItemTransfer(
                name="Garlic",
                category="Produce",
                status="running_low",
                default_store="Supermarket",
            ),
            PantryItemTransfer(
                name="Ground Beef",
                category="Meat & Seafood",
                status="out_of_stock",
                default_store="Butcher",
            ),
        ],
        recipes=[
            RecipeTransfer(
                title="Beef Lasagna",
                description="Family favorite baked pasta",
                prep_time_min=30,
                cook_time_min=45,
                instructions=(
                    "1. Brown the ground beef with garlic and tomato sauce.\n"
                    "2. Layer sheets, sauce, and cheese; bake 45 min at 180°C."
                ),
                tags=["Dinner", "Freezable"],
                ingredients=[
                    RecipeIngredientTransfer(
                        name="Ground Beef",
                        display_amount="500g",
                        category="Meat & Seafood",
                        default_store="Butcher",
                    ),
                    RecipeIngredientTransfer(
                        name="Garlic",
                        display_amount="3 cloves",
                        category="Produce",
                    ),
                    RecipeIngredientTransfer(
                        name="Tomato Sauce",
                        display_amount="2 jars",
                        category="Dry Goods & Pantry",
                    ),
                ],
            ),
        ],
        freezer=[
            FreezerItemTransfer(
                name="Beef Lasagna",
                quantity=4,
                date_frozen=datetime.date.today(),
                recipe="Beef Lasagna",
            ),
        ],
    )


def export_data(db: Session) -> DataTransferPayload:
    stores = db.query(Store).order_by(Store.is_default.desc(), Store.name.asc()).all()
    staples = (
        db.query(StoreStaple)
        .options(joinedload(StoreStaple.store))
        .order_by(StoreStaple.item_name.asc())
        .all()
    )
    family_members = db.query(FamilyMember).order_by(FamilyMember.name.asc()).all()
    tags = db.query(Tag).order_by(Tag.name.asc()).all()
    ingredients = (
        db.query(Ingredient)
        .options(joinedload(Ingredient.default_store), joinedload(Ingredient.inventory))
        .order_by(Ingredient.name.asc())
        .all()
    )
    recipes = (
        db.query(Recipe)
        .options(
            selectinload(Recipe.tags),
            selectinload(Recipe.recipe_ingredients)
            .joinedload(RecipeIngredient.ingredient)
            .joinedload(Ingredient.default_store),
        )
        .order_by(Recipe.title.asc())
        .all()
    )
    freezer_items = (
        db.query(FreezerInventory)
        .options(joinedload(FreezerInventory.recipe))
        .order_by(FreezerInventory.date_frozen.desc(), FreezerInventory.name.asc())
        .all()
    )

    return DataTransferPayload(
        schema_version=1,
        stores=[
            StoreTransfer(name=s.name, icon=s.icon or "🛒", is_default=bool(s.is_default))
            for s in stores
        ],
        staples=[
            StapleTransfer(
                store=st.store.name,
                item_name=st.item_name,
                category=st.category,
            )
            for st in staples
            if st.store is not None
        ],
        family_members=[
            FamilyMemberTransfer(
                name=m.name,
                member_type=m.member_type,
                daily_meals_count=m.daily_meals_count,
                notes=m.notes,
            )
            for m in family_members
        ],
        tags=[
            TagTransfer(name=t.name, is_category_tag=bool(t.is_category_tag))
            for t in tags
        ],
        pantry=[
            PantryItemTransfer(
                name=ing.name,
                category=ing.category,
                status=ing.inventory.status if ing.inventory else "in_stock",
                default_store=ing.default_store.name if ing.default_store else None,
            )
            for ing in ingredients
        ],
        recipes=[
            RecipeTransfer(
                title=r.title,
                description=r.description,
                prep_time_min=r.prep_time_min or 0,
                cook_time_min=r.cook_time_min or 0,
                instructions=r.instructions,
                image_path=r.image_path,
                tags=[t.name for t in r.tags],
                ingredients=[
                    RecipeIngredientTransfer(
                        name=ri.ingredient.name,
                        display_amount=ri.display_amount,
                        category=ri.ingredient.category,
                        default_store=(
                            ri.ingredient.default_store.name
                            if ri.ingredient.default_store
                            else None
                        ),
                    )
                    for ri in r.recipe_ingredients
                    if ri.ingredient is not None
                ],
            )
            for r in recipes
        ],
        freezer=[
            FreezerItemTransfer(
                name=f.name,
                quantity=f.quantity,
                date_frozen=f.date_frozen,
                recipe=f.recipe.title if f.recipe else None,
            )
            for f in freezer_items
        ],
    )


def import_data(db: Session, req: DataImportRequest) -> DataImportResult:
    result = DataImportResult(dry_run=req.dry_run)
    payload = req.data
    update_existing = req.on_conflict == "update"

    try:
        # Load existing entities into case-insensitive lookup maps
        stores_by_key: dict[str, Store] = {
            _norm(s.name): s for s in db.query(Store).all()
        }
        tags_by_key: dict[str, Tag] = {
            _norm(t.name): t for t in db.query(Tag).all()
        }
        ingredients_by_key: dict[str, Ingredient] = {
            _norm(i.name): i
            for i in db.query(Ingredient).options(joinedload(Ingredient.inventory)).all()
        }
        recipes_by_key: dict[str, Recipe] = {
            _norm(r.title): r for r in db.query(Recipe).all()
        }
        staples_by_key: dict[tuple[int, str], StoreStaple] = {
            (st.store_id, _norm(st.item_name)): st for st in db.query(StoreStaple).all()
        }
        family_by_key: dict[str, FamilyMember] = {
            _norm(m.name): m for m in db.query(FamilyMember).all()
        }
        freezer_by_key: dict[tuple[str, datetime.date], FreezerInventory] = {
            (_norm(f.name), f.date_frozen): f for f in db.query(FreezerInventory).all()
        }

        def clear_default_stores() -> None:
            for existing_store in stores_by_key.values():
                existing_store.is_default = False

        def ensure_store(name: str) -> Store:
            key = _norm(name)
            store = stores_by_key.get(key)
            if store is None:
                store = Store(name=name.strip(), icon="🛒", is_default=False)
                db.add(store)
                db.flush()
                stores_by_key[key] = store
                result.stores.created += 1
            return store

        def ensure_tag(name: str, is_category_tag: bool = False) -> Tag:
            key = _norm(name)
            tag = tags_by_key.get(key)
            if tag is None:
                tag = Tag(name=name.strip(), is_category_tag=is_category_tag)
                db.add(tag)
                db.flush()
                tags_by_key[key] = tag
                result.tags.created += 1
            return tag

        # 1. Stores
        for store_in in payload.stores:
            key = _norm(store_in.name)
            existing = stores_by_key.get(key)
            if existing is None:
                if store_in.is_default:
                    clear_default_stores()
                store = Store(
                    name=store_in.name,
                    icon=store_in.icon or "🛒",
                    is_default=store_in.is_default,
                )
                db.add(store)
                db.flush()
                stores_by_key[key] = store
                result.stores.created += 1
            elif update_existing:
                if store_in.is_default:
                    clear_default_stores()
                existing.icon = store_in.icon or "🛒"
                existing.is_default = store_in.is_default
                result.stores.updated += 1
            else:
                result.stores.skipped += 1

        # 2. Store Staples
        for staple_in in payload.staples:
            store = ensure_store(staple_in.store)
            s_key = (store.id, _norm(staple_in.item_name))
            existing_staple = staples_by_key.get(s_key)
            normalized_cat = normalize_category(staple_in.category)
            if existing_staple is None:
                staple = StoreStaple(
                    store_id=store.id,
                    item_name=staple_in.item_name,
                    category=normalized_cat,
                )
                db.add(staple)
                db.flush()
                staples_by_key[s_key] = staple
                result.staples.created += 1
            elif update_existing:
                existing_staple.category = normalized_cat
                result.staples.updated += 1
            else:
                result.staples.skipped += 1

        # 3. Family Members
        for member_in in payload.family_members:
            key = _norm(member_in.name)
            existing_member = family_by_key.get(key)
            if existing_member is None:
                member = FamilyMember(
                    name=member_in.name,
                    member_type=member_in.member_type,
                    daily_meals_count=member_in.daily_meals_count,
                    notes=member_in.notes,
                )
                db.add(member)
                db.flush()
                family_by_key[key] = member
                result.family_members.created += 1
            elif update_existing:
                existing_member.member_type = member_in.member_type
                existing_member.daily_meals_count = member_in.daily_meals_count
                existing_member.notes = member_in.notes
                result.family_members.updated += 1
            else:
                result.family_members.skipped += 1

        # 4. Tags
        for tag_in in payload.tags:
            key = _norm(tag_in.name)
            existing_tag = tags_by_key.get(key)
            if existing_tag is None:
                tag = Tag(name=tag_in.name, is_category_tag=tag_in.is_category_tag)
                db.add(tag)
                db.flush()
                tags_by_key[key] = tag
                result.tags.created += 1
            elif update_existing:
                existing_tag.is_category_tag = tag_in.is_category_tag
                result.tags.updated += 1
            else:
                result.tags.skipped += 1

        # 5. Pantry (Ingredients + Inventory)
        for pantry_in in payload.pantry:
            key = _norm(pantry_in.name)
            existing_ing = ingredients_by_key.get(key)
            store_id = (
                ensure_store(pantry_in.default_store).id
                if pantry_in.default_store
                else None
            )
            normalized_cat = normalize_category(pantry_in.category)

            if existing_ing is None:
                ing = Ingredient(
                    name=pantry_in.name,
                    category=normalized_cat,
                    default_store_id=store_id,
                )
                db.add(ing)
                db.flush()
                inv = Inventory(ingredient_id=ing.id, status=pantry_in.status)
                db.add(inv)
                ing.inventory = inv
                db.flush()
                ingredients_by_key[key] = ing
                result.pantry.created += 1
            elif update_existing:
                existing_ing.category = normalized_cat
                if pantry_in.default_store is not None:
                    existing_ing.default_store_id = store_id
                if existing_ing.inventory is None:
                    inv = Inventory(ingredient_id=existing_ing.id, status=pantry_in.status)
                    db.add(inv)
                    existing_ing.inventory = inv
                else:
                    existing_ing.inventory.status = pantry_in.status
                result.pantry.updated += 1
            else:
                result.pantry.skipped += 1

        # 6. Recipes (auto-creates referenced tags & missing ingredients)
        for recipe_in in payload.recipes:
            key = _norm(recipe_in.title)
            existing_recipe = recipes_by_key.get(key)
            if existing_recipe is not None and not update_existing:
                result.recipes.skipped += 1
                continue

            resolved_tags: list[Tag] = []
            seen_tag_ids: set[int] = set()
            for tag_name in recipe_in.tags:
                tag = ensure_tag(tag_name)
                if tag.id not in seen_tag_ids:
                    resolved_tags.append(tag)
                    seen_tag_ids.add(tag.id)

            resolved_ingredients: list[tuple[Ingredient, str | None]] = []
            for ri_in in recipe_in.ingredients:
                ing_key = _norm(ri_in.name)
                ing = ingredients_by_key.get(ing_key)
                if ing is None:
                    ri_store_id = (
                        ensure_store(ri_in.default_store).id
                        if ri_in.default_store
                        else None
                    )
                    ing = Ingredient(
                        name=ri_in.name,
                        category=normalize_category(ri_in.category),
                        default_store_id=ri_store_id,
                    )
                    db.add(ing)
                    db.flush()
                    inv = Inventory(
                        ingredient_id=ing.id,
                        status=req.missing_ingredient_status,
                    )
                    db.add(inv)
                    ing.inventory = inv
                    db.flush()
                    ingredients_by_key[ing_key] = ing
                    result.pantry.created += 1
                resolved_ingredients.append((ing, ri_in.display_amount))

            if existing_recipe is None:
                recipe = Recipe(
                    title=recipe_in.title,
                    description=recipe_in.description,
                    prep_time_min=recipe_in.prep_time_min,
                    cook_time_min=recipe_in.cook_time_min,
                    instructions=recipe_in.instructions,
                    image_path=recipe_in.image_path,
                )
                recipe.tags = resolved_tags
                db.add(recipe)
                db.flush()
                for ing, amount in resolved_ingredients:
                    db.add(
                        RecipeIngredient(
                            recipe_id=recipe.id,
                            ingredient_id=ing.id,
                            display_amount=amount,
                        )
                    )
                db.flush()
                recipes_by_key[key] = recipe
                result.recipes.created += 1
            else:
                existing_recipe.description = recipe_in.description
                existing_recipe.prep_time_min = recipe_in.prep_time_min
                existing_recipe.cook_time_min = recipe_in.cook_time_min
                existing_recipe.instructions = recipe_in.instructions
                existing_recipe.image_path = recipe_in.image_path
                existing_recipe.tags = resolved_tags
                db.query(RecipeIngredient).filter(
                    RecipeIngredient.recipe_id == existing_recipe.id
                ).delete()
                for ing, amount in resolved_ingredients:
                    db.add(
                        RecipeIngredient(
                            recipe_id=existing_recipe.id,
                            ingredient_id=ing.id,
                            display_amount=amount,
                        )
                    )
                db.flush()
                result.recipes.updated += 1

        # 7. Freezer Inventory
        today = datetime.date.today()
        for freezer_in in payload.freezer:
            date_frozen = freezer_in.date_frozen or today
            recipe_id: int | None = None
            if freezer_in.recipe:
                linked_recipe = recipes_by_key.get(_norm(freezer_in.recipe))
                if linked_recipe:
                    recipe_id = linked_recipe.id
                else:
                    result.warnings.append(
                        f"Freezer item '{freezer_in.name}' references unknown recipe "
                        f"'{freezer_in.recipe}'; imported without recipe link."
                    )

            f_key = (_norm(freezer_in.name), date_frozen)
            existing_freezer = freezer_by_key.get(f_key)
            if existing_freezer is None:
                item = FreezerInventory(
                    name=freezer_in.name,
                    quantity=freezer_in.quantity,
                    date_frozen=date_frozen,
                    recipe_id=recipe_id,
                )
                db.add(item)
                db.flush()
                freezer_by_key[f_key] = item
                result.freezer.created += 1
            elif update_existing:
                existing_freezer.quantity = freezer_in.quantity
                if freezer_in.recipe is not None:
                    existing_freezer.recipe_id = recipe_id
                result.freezer.updated += 1
            else:
                result.freezer.skipped += 1

        if req.dry_run:
            db.rollback()
        else:
            db.commit()
    except Exception:
        db.rollback()
        raise

    return result
