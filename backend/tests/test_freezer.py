def test_freezer_inventory_crud(client):
    res = client.post("/api/freezer", json={"name": "Lasagna Portions", "quantity": 4})
    assert res.status_code == 201
    item = res.json()
    assert item["name"] == "Lasagna Portions"
    assert item["quantity"] == 4

    put_res = client.put(f"/api/freezer/{item['id']}", json={"quantity": 3})
    assert put_res.status_code == 200
    assert put_res.json()["quantity"] == 3

    del_res = client.delete(f"/api/freezer/{item['id']}")
    assert del_res.status_code == 204
