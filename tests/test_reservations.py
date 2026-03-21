import datetime as dt


def _book(client, restaurant_id, auth_headers, time_slot="18:00"):
    tomorrow = (dt.date.today() + dt.timedelta(days=1)).isoformat()
    resp = client.post(
        f"/restaurants/{restaurant_id}/book",
        json={
            "date": tomorrow,
            "time_slot": time_slot,
            "party_size": 2,
            "guest_name": "John Doe",
            "guest_email": "john@example.com",
        },
        headers=auth_headers,
    )
    return resp


def test_my_reservations_empty(client, auth_headers):
    resp = client.get("/reservations/my", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["reservations"] == []


def test_my_reservations_after_booking(client, sample_restaurant, auth_headers):
    _book(client, sample_restaurant.id, auth_headers)
    resp = client.get("/reservations/my", headers=auth_headers)
    assert resp.status_code == 200
    reservations = resp.json()["reservations"]
    assert len(reservations) == 1
    assert reservations[0]["restaurant_name"] == "Test Restaurant"


def test_cancel_reservation(client, sample_restaurant, auth_headers):
    book_resp = _book(client, sample_restaurant.id, auth_headers)
    res_id = book_resp.json()["reservation"]["id"]

    resp = client.delete(f"/reservations/{res_id}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["reservation"]["status"] == "cancelled"


def test_cancel_already_cancelled(client, sample_restaurant, auth_headers):
    book_resp = _book(client, sample_restaurant.id, auth_headers)
    res_id = book_resp.json()["reservation"]["id"]

    client.delete(f"/reservations/{res_id}", headers=auth_headers)
    resp = client.delete(f"/reservations/{res_id}", headers=auth_headers)
    assert resp.status_code == 404


def test_cancel_nonexistent(client, auth_headers):
    resp = client.delete("/reservations/99999", headers=auth_headers)
    assert resp.status_code == 404


def test_my_reservations_unauthenticated(client):
    resp = client.get("/reservations/my")
    assert resp.status_code == 401


def test_multiple_bookings_different_times(client, sample_restaurant, auth_headers):
    resp1 = _book(client, sample_restaurant.id, auth_headers, "18:00")
    assert resp1.status_code == 201

    resp2 = _book(client, sample_restaurant.id, auth_headers, "19:00")
    assert resp2.status_code == 201

    resp = client.get("/reservations/my", headers=auth_headers)
    assert len(resp.json()["reservations"]) == 2
