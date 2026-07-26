def test_family_member_crud(client):
    # Create Adult member with 3 meals
    res1 = client.post(
        "/api/family-members",
        json={"name": "Adult 1", "member_type": "adult", "daily_meals_count": 3},
    )
    assert res1.status_code == 201
    member1 = res1.json()
    assert member1["name"] == "Adult 1"
    assert member1["daily_meals_count"] == 3

    # Create Baby member with 4 meals
    res2 = client.post(
        "/api/family-members",
        json={
            "name": "Baby Leo",
            "member_type": "baby",
            "daily_meals_count": 4,
            "notes": "Pureed meals & milk",
        },
    )
    assert res2.status_code == 201
    member2 = res2.json()
    assert member2["daily_meals_count"] == 4
    assert member2["member_type"] == "baby"

    # List members
    list_res = client.get("/api/family-members")
    assert len(list_res.json()) == 2

    # Update member
    put_res = client.put(f"/api/family-members/{member2['id']}", json={"daily_meals_count": 5})
    assert put_res.status_code == 200
    assert put_res.json()["daily_meals_count"] == 5

    # Delete member
    del_res = client.delete(f"/api/family-members/{member1['id']}")
    assert del_res.status_code == 204
