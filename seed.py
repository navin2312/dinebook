from app.database import SessionLocal, engine, Base
from app.models import Restaurant, Table

Base.metadata.create_all(bind=engine)

db = SessionLocal()

existing = db.query(Restaurant).filter(Restaurant.name == "The Golden Fork").first()
if existing:
    print(f"Seed data already exists (restaurant id: {existing.id}), skipping.")
    db.close()
else:
    restaurant = Restaurant(name="The Golden Fork")
    db.add(restaurant)
    db.flush()

    tables = [
        Table(restaurant_id=restaurant.id, label="Table 1", capacity=2),
        Table(restaurant_id=restaurant.id, label="Table 2", capacity=2),
        Table(restaurant_id=restaurant.id, label="Table 3", capacity=4),
        Table(restaurant_id=restaurant.id, label="Table 4", capacity=4),
        Table(restaurant_id=restaurant.id, label="Table 5", capacity=6),
        Table(restaurant_id=restaurant.id, label="Patio A", capacity=4),
        Table(restaurant_id=restaurant.id, label="Patio B", capacity=8),
        Table(restaurant_id=restaurant.id, label="Private Room", capacity=12),
    ]
    db.add_all(tables)
    db.commit()

    print(f"Seeded restaurant: {restaurant.name} (id: {restaurant.id}) with {len(tables)} tables")
    db.close()
