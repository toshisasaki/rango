def test_meal_review_cooked_workflow(client):
    # Setup store, ingredient, recipe, and meal plan
    store = client.post("/api/stores", json={"name": "Supermarket", "is_default": True}).json()
    ing = client.post(
        "/api/ingredients",
        json={"name": "Garlic", "category": "Produce", "default_store_id": store["id"]},
    ).json()

    recipe = client.post(
        "/api/recipes",
        json={
            "title": "Garlic Bread",
            "ingredients": [{"ingredient_id": ing["id"], "display_amount": "3 cloves"}],
        },
    ).json()

    plan = client.post(
        "/api/meal-plans",
        json={"plan_date": "2026-07-27", "meal_type": "lunch", "recipe_id": recipe["id"]},
    ).json()

    # Submit review with cooked outcome and depleting ingredient
    rev_res = client.post(
        "/api/reviews",
        json={
            "meal_plan_id": plan["id"],
            "outcome": "cooked",
            "notes": "Delicious!",
            "depleting_ingredient_ids": [ing["id"]],
            "extra_portions_frozen": 2,
        },
    )
    assert rev_res.status_code == 201

    # Verify inventory flip
    inv_res = client.get("/api/inventory")
    garlic_inv = [i for i in inv_res.json() if i["ingredient_id"] == ing["id"]][0]
    assert garlic_inv["status"] == "out_of_stock"

    # Verify queued on grocery list
    g_res = client.get("/api/grocery")
    garlic_g = [g for g in g_res.json() if g["item_name"] == "Garlic"]
    assert len(garlic_g) == 1

    # Verify extra portions added to freezer
    fz_res = client.get("/api/freezer")
    assert len(fz_res.json()) == 1
    assert fz_res.json()[0]["quantity"] == 2
    assert "Garlic Bread" in fz_res.json()[0]["name"]


def test_meal_review_freezer_decrement(client):
    # Create freezer item
    fz_item = client.post("/api/freezer", json={"name": "Pre-made Chili", "quantity": 2}).json()

    # Plan meal using freezer item
    plan = client.post(
        "/api/meal-plans",
        json={
            "plan_date": "2026-07-27",
            "meal_type": "dinner",
            "freezer_item_id": fz_item["id"],
            "is_freezer_meal": True,
        },
    ).json()

    # Review as freezer meal eaten
    rev_res = client.post(
        "/api/reviews",
        json={"meal_plan_id": plan["id"], "outcome": "freezer"},
    )
    assert rev_res.status_code == 201

    # Verify freezer count decremented to 1
    fz_check = client.get("/api/freezer")
    assert fz_check.json()[0]["quantity"] == 1

    # Re-reviewing the same meal plan must fail with 409 Conflict and not decrement again
    dup_res = client.post(
        "/api/reviews",
        json={"meal_plan_id": plan["id"], "outcome": "freezer"},
    )
    assert dup_res.status_code == 409
    assert client.get("/api/freezer").json()[0]["quantity"] == 1
