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

    # Reject invalid status in bulk audit
    bad_status = client.post(
        "/api/inventory/bulk-audit",
        json={"items": [{"ingredient_id": ing1["id"], "status": "bogus"}]},
    )
    assert bad_status.status_code == 422

    # Reject unknown ingredient_id in bulk audit
    missing_ing = client.post(
        "/api/inventory/bulk-audit",
        json={"items": [{"ingredient_id": 99999, "status": "in_stock"}]},
    )
    assert missing_ing.status_code == 404
