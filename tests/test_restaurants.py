import datetime as dt


def test_list_restaurants_empty(client):
    resp = client.get("/restaurants")
    assert resp.status_code == 200
    data = resp.json()
    assert data["restaurants"] == []
    assert data["total"] == 0


def test_list_restaurants(client, sample_restaurant):
    resp = client.get("/restaurants")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 1
    assert data["restaurants"][0]["name"] == "Test Restaurant"


def test_list_restaurants_filter_city(client, sample_restaurant):
    resp = client.get("/restaurants?city=Mumbai")
    assert resp.status_code == 200
    assert resp.json()["total"] == 1

    resp = client.get("/restaurants?city=Delhi")
    assert resp.status_code == 200
    assert resp.json()["total"] == 0


def test_list_restaurants_filter_cuisine(client, sample_restaurant):
    resp = client.get("/restaurants?cuisine=Indian")
    assert resp.json()["total"] == 1

    resp = client.get("/restaurants?cuisine=Italian")
    assert resp.json()["total"] == 0


def test_list_restaurants_search(client, sample_restaurant):
    resp = client.get("/restaurants?q=Test")
    assert resp.json()["total"] == 1

    resp = client.get("/restaurants?q=Nonexistent")
    assert resp.json()["total"] == 0


def test_list_restaurants_sort(client, sample_restaurant):
    resp = client.get("/restaurants?sortBy=price_asc")
    assert resp.status_code == 200

    resp = client.get("/restaurants?sortBy=price_desc")
    assert resp.status_code == 200

    resp = client.get("/restaurants?sortBy=discount")
    assert resp.status_code == 200


def test_restaurant_detail(client, sample_restaurant):
    resp = client.get(f"/restaurants/{sample_restaurant.id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["restaurant"]["name"] == "Test Restaurant"
    assert "tables" in data["restaurant"]
    assert len(data["restaurant"]["tables"]) == 3


def test_restaurant_detail_not_found(client):
    resp = client.get("/restaurants/99999")
    assert resp.status_code == 404


def test_available_slots(client, sample_restaurant):
    tomorrow = (dt.date.today() + dt.timedelta(days=1)).isoformat()
    resp = client.get(f"/restaurants/{sample_restaurant.id}/available-slots?date={tomorrow}&partySize=2")
    assert resp.status_code == 200
    data = resp.json()
    assert "slots" in data
    assert len(data["slots"]) > 0
    assert all(s["available_tables"] > 0 for s in data["slots"])


def test_book_restaurant(client, sample_restaurant, auth_headers):
    tomorrow = (dt.date.today() + dt.timedelta(days=1)).isoformat()
    resp = client.post(
        f"/restaurants/{sample_restaurant.id}/book",
        json={
            "date": tomorrow,
            "time_slot": "18:00",
            "party_size": 2,
            "guest_name": "John Doe",
            "guest_email": "john@example.com",
        },
        headers=auth_headers,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["reservation"]["status"] == "confirmed"
    assert data["reservation"]["guest_name"] == "John Doe"


def test_book_restaurant_unauthenticated(client, sample_restaurant):
    tomorrow = (dt.date.today() + dt.timedelta(days=1)).isoformat()
    resp = client.post(
        f"/restaurants/{sample_restaurant.id}/book",
        json={
            "date": tomorrow,
            "time_slot": "18:00",
            "party_size": 2,
            "guest_name": "John Doe",
            "guest_email": "john@example.com",
        },
    )
    assert resp.status_code == 401


def test_book_restaurant_invalid_party_size(client, sample_restaurant, auth_headers):
    tomorrow = (dt.date.today() + dt.timedelta(days=1)).isoformat()
    resp = client.post(
        f"/restaurants/{sample_restaurant.id}/book",
        json={
            "date": tomorrow,
            "time_slot": "18:00",
            "party_size": 0,
            "guest_name": "John Doe",
            "guest_email": "john@example.com",
        },
        headers=auth_headers,
    )
    assert resp.status_code == 422


def test_book_restaurant_invalid_time(client, sample_restaurant, auth_headers):
    tomorrow = (dt.date.today() + dt.timedelta(days=1)).isoformat()
    resp = client.post(
        f"/restaurants/{sample_restaurant.id}/book",
        json={
            "date": tomorrow,
            "time_slot": "invalid",
            "party_size": 2,
            "guest_name": "John Doe",
            "guest_email": "john@example.com",
        },
        headers=auth_headers,
    )
    assert resp.status_code == 422


def test_book_restaurant_past_date(client, sample_restaurant, auth_headers):
    yesterday = (dt.date.today() - dt.timedelta(days=1)).isoformat()
    resp = client.post(
        f"/restaurants/{sample_restaurant.id}/book",
        json={
            "date": yesterday,
            "time_slot": "18:00",
            "party_size": 2,
            "guest_name": "John Doe",
            "guest_email": "john@example.com",
        },
        headers=auth_headers,
    )
    assert resp.status_code == 422
