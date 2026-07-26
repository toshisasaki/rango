def test_meal_plan_creation_and_query(client):
    # Create store and ingredient and recipe
    recipe_res = client.post("/api/recipes", json={"title": "Chicken Curry"})
    recipe_id = recipe_res.json()["id"]

    plan_res = client.post(
        "/api/meal-plans",
        json={
            "plan_date": "2026-07-27",
            "meal_type": "dinner",
            "recipe_id": recipe_id,
        },
    )
    assert plan_res.status_code == 201
    plan = plan_res.json()
    assert plan["plan_date"] == "2026-07-27"
    assert plan["meal_type"] == "dinner"
    assert plan["recipe"]["title"] == "Chicken Curry"

    # Upsert same slot
    upsert_res = client.post(
        "/api/meal-plans",
        json={
            "plan_date": "2026-07-27",
            "meal_type": "dinner",
            "recipe_id": None,
            "is_freezer_meal": True,
        },
    )
    assert upsert_res.status_code == 201
    updated = upsert_res.json()
    assert updated["id"] == plan["id"]
    assert updated["is_freezer_meal"] is True
