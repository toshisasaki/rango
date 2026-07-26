def test_create_and_list_stores(client):
    response = client.post("/api/stores", json={"name": "Supermarket", "icon": "🏬", "is_default": True})
    assert response.status_code == 201
    store = response.json()
    assert store["name"] == "Supermarket"
    assert store["is_default"] is True

    # Create another store setting default
    res2 = client.post("/api/stores", json={"name": "Drugstore", "icon": "💊", "is_default": True})
    assert res2.status_code == 201
    assert res2.json()["is_default"] is True

    # Verify first store is no longer default
    res_get = client.get(f"/api/stores/{store['id']}")
    assert res_get.json()["is_default"] is False

    res_all = client.get("/api/stores")
    assert len(res_all.json()) == 2
