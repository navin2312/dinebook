import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, StaticPool
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.main import app

SQLALCHEMY_TEST_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_TEST_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def db_session():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def auth_headers(client):
    client.post("/auth/register", json={
        "email": "test@example.com",
        "password": "testpassword123",
        "full_name": "Test User",
    })
    resp = client.post("/auth/login", data={
        "username": "test@example.com",
        "password": "testpassword123",
    })
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_headers(client, db_session):
    from app.models import User
    from app.auth import hash_password

    admin = User(
        email="admin@example.com",
        hashed_password=hash_password("adminpassword123"),
        full_name="Admin User",
        is_admin=True,
    )
    db_session.add(admin)
    db_session.commit()

    resp = client.post("/auth/login", data={
        "username": "admin@example.com",
        "password": "adminpassword123",
    })
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def sample_restaurant(db_session):
    from app.models import Restaurant, Table

    restaurant = Restaurant(
        name="Test Restaurant",
        cuisine="Indian",
        description="A test restaurant",
        address="123 Test St",
        city="Mumbai",
        rating=4.5,
        rating_count=10,
        price_range=2,
        discount_percent=15,
        opening_time="11:00",
        closing_time="23:00",
        is_active=True,
    )
    db_session.add(restaurant)
    db_session.flush()

    for i in range(3):
        table = Table(
            restaurant_id=restaurant.id,
            label=f"T{i+1}",
            capacity=(i + 1) * 2,
        )
        db_session.add(table)

    db_session.commit()
    db_session.refresh(restaurant)
    return restaurant
