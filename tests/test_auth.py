def test_register_success(client):
    resp = client.post("/auth/register", json={
        "email": "new@example.com",
        "password": "password123",
        "full_name": "New User",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "new@example.com"
    assert data["full_name"] == "New User"
    assert "hashed_password" not in data


def test_register_duplicate_email(client):
    client.post("/auth/register", json={
        "email": "dup@example.com",
        "password": "password123",
        "full_name": "User One",
    })
    resp = client.post("/auth/register", json={
        "email": "dup@example.com",
        "password": "password456",
        "full_name": "User Two",
    })
    assert resp.status_code == 409


def test_register_short_password(client):
    resp = client.post("/auth/register", json={
        "email": "short@example.com",
        "password": "1234567",
        "full_name": "Short Pass",
    })
    assert resp.status_code == 422


def test_register_invalid_email(client):
    resp = client.post("/auth/register", json={
        "email": "not-an-email",
        "password": "password123",
        "full_name": "Bad Email",
    })
    assert resp.status_code == 422


def test_register_short_name(client):
    resp = client.post("/auth/register", json={
        "email": "name@example.com",
        "password": "password123",
        "full_name": "A",
    })
    assert resp.status_code == 422


def test_login_success(client):
    client.post("/auth/register", json={
        "email": "login@example.com",
        "password": "password123",
        "full_name": "Login User",
    })
    resp = client.post("/auth/login", data={
        "username": "login@example.com",
        "password": "password123",
    })
    assert resp.status_code == 200
    assert "access_token" in resp.json()
    assert resp.json()["token_type"] == "bearer"


def test_login_wrong_password(client):
    client.post("/auth/register", json={
        "email": "wrong@example.com",
        "password": "password123",
        "full_name": "Wrong Pass",
    })
    resp = client.post("/auth/login", data={
        "username": "wrong@example.com",
        "password": "wrongpassword",
    })
    assert resp.status_code == 401


def test_login_nonexistent_user(client):
    resp = client.post("/auth/login", data={
        "username": "nobody@example.com",
        "password": "password123",
    })
    assert resp.status_code == 401


def test_me_authenticated(client, auth_headers):
    resp = client.get("/auth/me", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["email"] == "test@example.com"


def test_me_unauthenticated(client):
    resp = client.get("/auth/me")
    assert resp.status_code == 401


def test_me_invalid_token(client):
    resp = client.get("/auth/me", headers={"Authorization": "Bearer invalid_token"})
    assert resp.status_code == 401
