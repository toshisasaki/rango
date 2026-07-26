def test_recipe_crud(client):
    tag_res = client.post("/api/tags", json={"name": "Adult", "is_category_tag": True})
    tag_id = tag_res.json()["id"]

    ing_res = client.post("/api/ingredients", json={"name": "Pasta", "category": "Dry Goods"})
    ing_id = ing_res.json()["id"]

    recipe_res = client.post(
        "/api/recipes",
        json={
            "title": "Spaghetti Carbonara",
            "description": "Classic Roman pasta dish",
            "prep_time_min": 10,
            "cook_time_min": 15,
            "instructions": "1. Boil pasta\n2. Fry pancetta\n3. Mix eggs and cheese",
            "tag_ids": [tag_id],
            "ingredients": [{"ingredient_id": ing_id, "display_amount": "200g"}],
        },
    )
    assert recipe_res.status_code == 201
    recipe = recipe_res.json()
    assert recipe["title"] == "Spaghetti Carbonara"
    assert len(recipe["tags"]) == 1
    assert len(recipe["recipe_ingredients"]) == 1

    # Filter recipes by tag
    filter_res = client.get(f"/api/recipes?tag_id={tag_id}")
    assert len(filter_res.json()) == 1
