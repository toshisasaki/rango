def test_inventory_status_and_bulk_audit(client):
    ing1 = client.post("/api/ingredients", json={"name": "Milk"}).json()
    ing2 = client.post("/api/ingredients", json={"name": "Eggs"}).json()

    # Bulk audit update
    audit_res = client.post(
        "/api/inventory/bulk-audit",
        json={
            "items": [
                {"ingredient_id": ing1["id"], "status": "running_low"},
                {"ingredient_id": ing2["id"], "status": "out_of_stock"},
            ]
        },
    )
    assert audit_res.status_code == 200
    assert len(audit_res.json()) == 2

    # Check status
    inv_low = client.get("/api/inventory?status=running_low")
    assert len(inv_low.json()) == 1
    assert inv_low.json()[0]["ingredient_id"] == ing1["id"]
