def test_create_review(client, sample_restaurant, auth_headers):
    resp = client.post("/reviews", json={
        "restaurant_id": sample_restaurant.id,
        "rating": 4,
        "comment": "Great food!",
    }, headers=auth_headers)
    assert resp.status_code == 201
    data = resp.json()["review"]
    assert data["rating"] == 4
    assert data["comment"] == "Great food!"
    assert data["user_name"] == "Test User"


def test_create_review_unauthenticated(client, sample_restaurant):
    resp = client.post("/reviews", json={
        "restaurant_id": sample_restaurant.id,
        "rating": 4,
        "comment": "Great food!",
    })
    assert resp.status_code == 401


def test_create_review_invalid_rating_high(client, sample_restaurant, auth_headers):
    resp = client.post("/reviews", json={
        "restaurant_id": sample_restaurant.id,
        "rating": 6,
        "comment": "Too high",
    }, headers=auth_headers)
    assert resp.status_code == 422


def test_create_review_invalid_rating_low(client, sample_restaurant, auth_headers):
    resp = client.post("/reviews", json={
        "restaurant_id": sample_restaurant.id,
        "rating": 0,
        "comment": "Too low",
    }, headers=auth_headers)
    assert resp.status_code == 422


def test_duplicate_review(client, sample_restaurant, auth_headers):
    client.post("/reviews", json={
        "restaurant_id": sample_restaurant.id,
        "rating": 4,
        "comment": "First review",
    }, headers=auth_headers)

    resp = client.post("/reviews", json={
        "restaurant_id": sample_restaurant.id,
        "rating": 5,
        "comment": "Second review",
    }, headers=auth_headers)
    assert resp.status_code == 409


def test_review_nonexistent_restaurant(client, auth_headers):
    resp = client.post("/reviews", json={
        "restaurant_id": 99999,
        "rating": 4,
        "comment": "No restaurant",
    }, headers=auth_headers)
    assert resp.status_code == 404


def test_get_reviews(client, sample_restaurant, auth_headers):
    client.post("/reviews", json={
        "restaurant_id": sample_restaurant.id,
        "rating": 5,
        "comment": "Amazing!",
    }, headers=auth_headers)

    resp = client.get(f"/restaurants/{sample_restaurant.id}/reviews")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 1
    assert data["reviews"][0]["rating"] == 5


def test_get_reviews_sort(client, sample_restaurant, auth_headers):
    resp = client.get(f"/restaurants/{sample_restaurant.id}/reviews?sortBy=highest")
    assert resp.status_code == 200

    resp = client.get(f"/restaurants/{sample_restaurant.id}/reviews?sortBy=lowest")
    assert resp.status_code == 200

    resp = client.get(f"/restaurants/{sample_restaurant.id}/reviews?sortBy=newest")
    assert resp.status_code == 200


def test_review_updates_restaurant_rating(client, sample_restaurant, auth_headers, db_session):
    from app.models import Restaurant

    client.post("/reviews", json={
        "restaurant_id": sample_restaurant.id,
        "rating": 5,
        "comment": "Perfect!",
    }, headers=auth_headers)

    db_session.expire_all()
    restaurant = db_session.query(Restaurant).filter(Restaurant.id == sample_restaurant.id).first()
    assert restaurant.rating == 5.0
    assert restaurant.rating_count == 1
