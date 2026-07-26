def test_daily_visitors_crud(client):
    res1 = client.post(
        "/api/visitors",
        json={
            "visit_date": "2026-08-01",
            "adult_visitors": 2,
            "child_visitors": 1,
            "notes": "Grandparents & cousin visiting for weekend",
        },
    )
    assert res1.status_code == 201
    v = res1.json()
    assert v["visit_date"] == "2026-08-01"
    assert v["adult_visitors"] == 2

    # Query range
    query_res = client.get("/api/visitors?start_date=2026-08-01&end_date=2026-08-02")
    assert len(query_res.json()) == 1

    # Update visitors
    put_res = client.put(f"/api/visitors/{v['id']}", json={"adult_visitors": 3})
    assert put_res.status_code == 200
    assert put_res.json()["adult_visitors"] == 3

    # Delete visitor entry
    del_res = client.delete(f"/api/visitors/{v['id']}")
    assert del_res.status_code == 204
