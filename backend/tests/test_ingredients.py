def test_ingredient_crud_and_auto_inventory(client):
    # Create store
    store_res = client.post("/api/stores", json={"name": "Grocery Outlet"})
    store_id = store_res.json()["id"]

    # Create ingredient
    ing_res = client.post(
        "/api/ingredients",
        json={"name": "Olive Oil", "category": "Pantry", "default_store_id": store_id},
    )
    assert ing_res.status_code == 201
    ing = ing_res.json()
    assert ing["name"] == "Olive Oil"

    # Verify inventory entry was automatically created
    inv_res = client.get("/api/inventory")
    assert inv_res.status_code == 200
    inv_list = inv_res.json()
    assert len(inv_list) == 1
    assert inv_list[0]["ingredient_id"] == ing["id"]
    assert inv_list[0]["status"] == "in_stock"
