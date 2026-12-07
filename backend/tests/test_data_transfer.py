from app.models.models import (
    FamilyMember,
    FreezerInventory,
    Ingredient,
    Inventory,
    Recipe,
    Store,
    StoreStaple,
    Tag,
)


def _sample_payload():
    return {
        "schema_version": 1,
        "stores": [
            {"name": "Supermarket", "icon": "🛒", "is_default": True},
            {"name": "Butcher", "icon": "🥩", "is_default": False},
        ],
        "staples": [
            {
                "store": "Supermarket",
                "item_name": "Paper Towels",
                "category": "higiene e limpeza",
            }
        ],
        "family_members": [
            {"name": "Alice", "member_type": "adult", "daily_meals_count": 3},
            {"name": "Leo", "member_type": "child", "daily_meals_count": 4, "notes": "No nuts"},
        ],
        "tags": [
            {"name": "Dinner", "is_category_tag": True},
        ],
        "pantry": [
            {
                "name": "Olive Oil",
                "category": "pantry",
                "status": "in_stock",
                "default_store": "Supermarket",
            },
            {
                "name": "Garlic",
                "category": "hortifruti",
                "status": "running_low",
                "default_store": "Supermarket",
            },
        ],
        "recipes": [
            {
                "title": "Beef Lasagna",
                "description": "Baked pasta",
                "prep_time_min": 30,
                "cook_time_min": 45,
                "instructions": "1. Cook\n2. Bake",
                "tags": ["Dinner", "Freezable", "Dinner"],
                "ingredients": [
                    {"name": "Garlic", "display_amount": "3 cloves"},
                    {
                        "name": "Ground Beef",
                        "display_amount": "500g",
                        "category": "carnes",
                        "default_store": "Butcher",
                    },
                ],
            }
        ],
        "freezer": [
            {
                "name": "Beef Lasagna",
                "quantity": 4,
                "date_frozen": "2026-12-01",
                "recipe": "Beef Lasagna",
            },
            {
                "name": "Mystery Soup",
                "quantity": 2,
                "date_frozen": "2026-12-02",
                "recipe": "Nonexistent Recipe",
            },
        ],
    }


def test_full_import_and_auto_created_references(client, db_session):
    res = client.post(
        "/api/data/import",
        json={
            "data": _sample_payload(),
            "on_conflict": "skip",
            "missing_ingredient_status": "out_of_stock",
            "dry_run": False,
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["dry_run"] is False
    assert body["stores"] == {"created": 2, "updated": 0, "skipped": 0}
    assert body["staples"] == {"created": 1, "updated": 0, "skipped": 0}
    assert body["family_members"] == {"created": 2, "updated": 0, "skipped": 0}
    # Dinner (explicit) + Freezable (auto-created from recipe, deduped Dinner)
    assert body["tags"] == {"created": 2, "updated": 0, "skipped": 0}
    # Olive Oil + Garlic (pantry) + Ground Beef (auto-created from recipe)
    assert body["pantry"] == {"created": 3, "updated": 0, "skipped": 0}
    assert body["recipes"] == {"created": 1, "updated": 0, "skipped": 0}
    assert body["freezer"] == {"created": 2, "updated": 0, "skipped": 0}
    assert len(body["warnings"]) == 1
    assert "Nonexistent Recipe" in body["warnings"][0]

    # Verify normalized categories & statuses
    garlic = db_session.query(Ingredient).filter(Ingredient.name == "Garlic").first()
    assert garlic is not None
    assert garlic.category == "Produce"
    assert garlic.inventory.status == "running_low"

    beef = db_session.query(Ingredient).filter(Ingredient.name == "Ground Beef").first()
    assert beef is not None
    assert beef.category == "Meat & Seafood"
    assert beef.inventory.status == "out_of_stock"
    assert beef.default_store.name == "Butcher"

    # Verify freezer linked to recipe
    lasagna_recipe = db_session.query(Recipe).filter(Recipe.title == "Beef Lasagna").first()
    lasagna_freezer = (
        db_session.query(FreezerInventory)
        .filter(FreezerInventory.name == "Beef Lasagna")
        .first()
    )
    assert lasagna_freezer.recipe_id == lasagna_recipe.id

    staple = db_session.query(StoreStaple).first()
    assert staple.category == "Household & Hygiene"


def test_dry_run_does_not_persist_changes(client, db_session):
    res = client.post(
        "/api/data/import",
        json={"data": _sample_payload(), "dry_run": True},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["dry_run"] is True
    assert body["pantry"]["created"] == 3
    assert body["recipes"]["created"] == 1
    assert body["freezer"]["created"] == 2

    # Database should remain completely empty
    assert db_session.query(Store).count() == 0
    assert db_session.query(Ingredient).count() == 0
    assert db_session.query(Inventory).count() == 0
    assert db_session.query(Recipe).count() == 0
    assert db_session.query(FreezerInventory).count() == 0
    assert db_session.query(Tag).count() == 0
    assert db_session.query(FamilyMember).count() == 0


def test_idempotent_skip_and_update_conflict_modes(client, db_session):
    payload = _sample_payload()
    res1 = client.post("/api/data/import", json={"data": payload, "on_conflict": "skip"})
    assert res1.status_code == 200

    # Re-importing with skip should skip everything (and create nothing new)
    res2 = client.post("/api/data/import", json={"data": payload, "on_conflict": "skip"})
    assert res2.status_code == 200
    b2 = res2.json()
    assert b2["stores"] == {"created": 0, "updated": 0, "skipped": 2}
    assert b2["pantry"] == {"created": 0, "updated": 0, "skipped": 2}
    assert b2["recipes"] == {"created": 0, "updated": 0, "skipped": 1}
    assert b2["freezer"] == {"created": 0, "updated": 0, "skipped": 2}

    # Modify payload and re-import with on_conflict=update
    updated_payload = {
        "schema_version": 1,
        "stores": [{"name": "butcher", "icon": "🔪", "is_default": True}],
        "pantry": [{"name": "olive oil", "category": "Dry Goods & Pantry", "status": "out_of_stock"}],
        "recipes": [
            {
                "title": "beef lasagna",
                "prep_time_min": 20,
                "cook_time_min": 50,
                "instructions": "Updated instructions",
                "tags": ["Dinner"],
                "ingredients": [{"name": "Garlic", "display_amount": "5 cloves"}],
            }
        ],
        "freezer": [
            {"name": "beef lasagna", "quantity": 6, "date_frozen": "2026-12-01", "recipe": "Beef Lasagna"}
        ],
    }
    res3 = client.post(
        "/api/data/import",
        json={"data": updated_payload, "on_conflict": "update"},
    )
    assert res3.status_code == 200
    b3 = res3.json()
    assert b3["stores"]["updated"] == 1
    assert b3["pantry"]["updated"] == 1
    assert b3["recipes"]["updated"] == 1
    assert b3["freezer"]["updated"] == 1

    # Single default store invariant preserved
    default_stores = db_session.query(Store).filter(Store.is_default.is_(True)).all()
    assert len(default_stores) == 1
    assert default_stores[0].name == "Butcher"
    assert default_stores[0].icon == "🔪"

    oil = db_session.query(Ingredient).filter(Ingredient.name == "Olive Oil").first()
    assert oil.inventory.status == "out_of_stock"

    lasagna = db_session.query(Recipe).filter(Recipe.title == "Beef Lasagna").first()
    assert lasagna.prep_time_min == 20
    assert len(lasagna.recipe_ingredients) == 1
    assert lasagna.recipe_ingredients[0].display_amount == "5 cloves"

    freezer_item = (
        db_session.query(FreezerInventory)
        .filter(FreezerInventory.name == "Beef Lasagna")
        .first()
    )
    assert freezer_item.quantity == 6


def test_export_and_template_endpoints(client):
    tpl = client.get("/api/data/template")
    assert tpl.status_code == 200
    tpl_json = tpl.json()
    assert tpl_json["schema_version"] == 1
    assert len(tpl_json["pantry"]) > 0
    assert len(tpl_json["recipes"]) > 0
    assert len(tpl_json["freezer"]) > 0

    # Import template, then export it back
    imp = client.post("/api/data/import", json={"data": tpl_json})
    assert imp.status_code == 200

    exp = client.get("/api/data/export?download=true")
    assert exp.status_code == 200
    assert "attachment; filename=\"rango-backup-" in exp.headers.get("content-disposition", "")
    exported = exp.json()
    assert exported["schema_version"] == 1
    assert len(exported["stores"]) == len(tpl_json["stores"])
    assert len(exported["recipes"]) == len(tpl_json["recipes"])
    assert len(exported["freezer"]) == len(tpl_json["freezer"])
    assert any(p["name"] == "Tomato Sauce" for p in exported["pantry"])


def test_invalid_schema_version_rejected(client):
    res = client.post(
        "/api/data/import",
        json={"data": {"schema_version": 99, "pantry": []}},
    )
    assert res.status_code == 422
