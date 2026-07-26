def test_grocery_aggregation_and_pantry_exclusion(client):
    # Create Store
    store = client.post("/api/stores", json={"name": "Asian Market", "is_default": True}).json()

    # Create Ingredients: Rice (in_stock), Soy Sauce (out_of_stock), Tofu (running_low)
    ing_rice = client.post("/api/ingredients", json={"name": "Rice", "category": "Grains"}).json()
    ing_soy = client.post(
        "/api/ingredients",
        json={"name": "Soy Sauce", "category": "Condiments", "default_store_id": store["id"]},
    ).json()
    ing_tofu = client.post("/api/ingredients", json={"name": "Tofu", "category": "Produce"}).json()

    # Update inventory status: Rice -> in_stock, Soy Sauce -> out_of_stock, Tofu -> running_low
    client.post(
        "/api/inventory/bulk-audit",
        json={
            "items": [
                {"ingredient_id": ing_rice["id"], "status": "in_stock"},
                {"ingredient_id": ing_soy["id"], "status": "out_of_stock"},
                {"ingredient_id": ing_tofu["id"], "status": "running_low"},
            ]
        },
    )

    # Create Recipe with all 3 ingredients
    recipe = client.post(
        "/api/recipes",
        json={
            "title": "Tofu Stir-fry",
            "ingredients": [
                {"ingredient_id": ing_rice["id"], "display_amount": "2 cups"},
                {"ingredient_id": ing_soy["id"], "display_amount": "2 tbsp"},
                {"ingredient_id": ing_tofu["id"], "display_amount": "1 block"},
            ],
        },
    ).json()

    # Schedule meal plan for 2026-07-28
    client.post(
        "/api/meal-plans",
        json={
            "plan_date": "2026-07-28",
            "meal_type": "dinner",
            "recipe_id": recipe["id"],
        },
    )

    # Generate grocery list
    gen_res = client.post(
        "/api/grocery/generate",
        json={"start_date": "2026-07-27", "end_date": "2026-07-29"},
    )
    assert gen_res.status_code == 200
    items = gen_res.json()

    item_names = [i["item_name"] for i in items]
    # Rice is in_stock so it MUST be excluded!
    assert "Rice" not in item_names
    # Soy Sauce and Tofu MUST be included
    assert "Soy Sauce" in item_names
    assert "Tofu" in item_names

    # Check quick add manual item
    manual_res = client.post(
        "/api/grocery",
        json={"store_id": store["id"], "item_name": "Paper Towels", "category": "Household"},
    )
    assert manual_res.status_code == 201

    # Check list endpoint
    list_res = client.get("/api/grocery")
    assert len(list_res.json()) >= 3
