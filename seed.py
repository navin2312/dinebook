from app.database import SessionLocal, engine, Base
from app.models import Restaurant, Table, Review, User, City, MenuItem
from app.auth import hash_password

Base.metadata.create_all(bind=engine)

db = SessionLocal()

if db.query(Restaurant).count() > 0:
    print("Seed data already exists, skipping.")
    db.close()
else:
    # ──────────────────────────────────────────────
    # 1. Cities
    # ──────────────────────────────────────────────
    cities_data = [
        {"name": "Mumbai",    "slug": "mumbai",    "latitude": 19.0760, "longitude": 72.8777},
        {"name": "Delhi",     "slug": "delhi",     "latitude": 28.7041, "longitude": 77.1025},
        {"name": "Bangalore", "slug": "bangalore", "latitude": 12.9716, "longitude": 77.5946},
        {"name": "Pune",      "slug": "pune",      "latitude": 18.5204, "longitude": 73.8567},
        {"name": "Chennai",   "slug": "chennai",   "latitude": 13.0827, "longitude": 80.2707},
    ]
    for c in cities_data:
        db.add(City(**c))
    db.flush()
    print(f"Seeded {len(cities_data)} cities.")

    # ──────────────────────────────────────────────
    # 2. Restaurants (with tables)
    # ──────────────────────────────────────────────
    restaurants_data = [
        {
            "name": "The Golden Fork",
            "cuisine": "Continental",
            "description": "A fine-dining experience with European classics and a modern twist.",
            "address": "12, Linking Road, Bandra West",
            "city": "Mumbai",
            "image_url": "https://picsum.photos/seed/golden-fork/800/400",
            "rating": 4.5, "rating_count": 23, "price_range": 3, "discount_percent": 20,
            "opening_time": "12:00", "closing_time": "23:00",
            "latitude": 19.0596, "longitude": 72.8295,
            "tables": [("Table 1", 2), ("Table 2", 2), ("Table 3", 4), ("Table 4", 4),
                       ("Table 5", 6), ("Patio A", 4), ("Patio B", 8), ("Private Room", 12)],
        },
        {
            "name": "Spice Garden",
            "cuisine": "North Indian",
            "description": "Authentic North Indian flavors with rich curries and tandoori specialties.",
            "address": "45, Hill Road, Bandra West",
            "city": "Mumbai",
            "image_url": "https://picsum.photos/seed/spice-garden/800/400",
            "rating": 4.2, "rating_count": 45, "price_range": 2, "discount_percent": 15,
            "opening_time": "11:00", "closing_time": "23:00",
            "latitude": 19.0544, "longitude": 72.8268,
            "tables": [("Table 1", 2), ("Table 2", 2), ("Table 3", 4),
                       ("Table 4", 4), ("Table 5", 6), ("Family Table", 8)],
        },
        {
            "name": "Sakura House",
            "cuisine": "Japanese",
            "description": "Premium Japanese dining with fresh sushi, sashimi, and ramen.",
            "address": "7, Turner Road, Bandra West",
            "city": "Mumbai",
            "image_url": "https://picsum.photos/seed/sakura-house/800/400",
            "rating": 4.7, "rating_count": 18, "price_range": 4, "discount_percent": 0,
            "opening_time": "12:00", "closing_time": "22:30",
            "latitude": 19.0590, "longitude": 72.8310,
            "tables": [("Sushi Bar 1", 2), ("Sushi Bar 2", 2), ("Tatami Room A", 4),
                       ("Tatami Room B", 4), ("Private Dining", 6), ("Chef's Table", 8)],
        },
        {
            "name": "La Piazza",
            "cuisine": "Italian",
            "description": "Wood-fired pizzas, handmade pasta, and classic Italian wines.",
            "address": "23, Waterfield Road, Bandra West",
            "city": "Mumbai",
            "image_url": "https://picsum.photos/seed/la-piazza/800/400",
            "rating": 4.3, "rating_count": 34, "price_range": 3, "discount_percent": 10,
            "opening_time": "12:00", "closing_time": "23:00",
            "latitude": 19.0612, "longitude": 72.8358,
            "tables": [("Window Seat 1", 2), ("Window Seat 2", 2), ("Table 3", 4),
                       ("Table 4", 4), ("Garden Table", 6), ("Party Table", 10)],
        },
        {
            "name": "Dragon Wok",
            "cuisine": "Chinese",
            "description": "Indo-Chinese favorites and authentic Sichuan dishes.",
            "address": "89, S.V. Road, Andheri West",
            "city": "Mumbai",
            "image_url": "https://picsum.photos/seed/dragon-wok/800/400",
            "rating": 4.0, "rating_count": 56, "price_range": 2, "discount_percent": 25,
            "opening_time": "11:30", "closing_time": "23:30",
            "latitude": 19.1197, "longitude": 72.8464,
            "tables": [("Table 1", 2), ("Table 2", 2), ("Table 3", 4), ("Table 4", 4),
                       ("Round Table", 6), ("Banquet Hall", 12)],
        },
        {
            "name": "Dosa Republic",
            "cuisine": "South Indian",
            "description": "Crispy dosas, fluffy idlis, and aromatic filter coffee.",
            "address": "15, Linking Road, Andheri West",
            "city": "Mumbai",
            "image_url": "https://picsum.photos/seed/dosa-republic/800/400",
            "rating": 4.4, "rating_count": 72, "price_range": 1, "discount_percent": 30,
            "opening_time": "07:00", "closing_time": "22:00",
            "latitude": 19.1283, "longitude": 72.8361,
            "tables": [("Table 1", 2), ("Table 2", 2), ("Table 3", 4),
                       ("Table 4", 4), ("Family Table", 6)],
        },
        {
            "name": "The Burger Barn",
            "cuisine": "American",
            "description": "Gourmet burgers, loaded fries, and thick milkshakes.",
            "address": "33, Carter Road, Bandra West",
            "city": "Mumbai",
            "image_url": "https://picsum.photos/seed/burger-barn/800/400",
            "rating": 3.9, "rating_count": 41, "price_range": 2, "discount_percent": 0,
            "opening_time": "11:00", "closing_time": "23:00",
            "latitude": 19.0640, "longitude": 72.8235,
            "tables": [("Booth 1", 2), ("Booth 2", 2), ("Booth 3", 4),
                       ("Booth 4", 4), ("Outdoor 1", 6), ("Party Zone", 10)],
        },
        {
            "name": "Mezze & More",
            "cuisine": "Mediterranean",
            "description": "Hummus, falafel, shawarma, and grilled meats.",
            "address": "5, Pali Hill, Bandra West",
            "city": "Mumbai",
            "image_url": "https://picsum.photos/seed/mezze-more/800/400",
            "rating": 4.1, "rating_count": 29, "price_range": 3, "discount_percent": 10,
            "opening_time": "12:00", "closing_time": "23:00",
            "latitude": 19.0635, "longitude": 72.8280,
            "tables": [("Terrace 1", 2), ("Terrace 2", 2), ("Indoor 1", 4),
                       ("Indoor 2", 4), ("Lounge", 6), ("Private Dining", 8)],
        },
    ]

    seed_user = User(
        email="foodie@dinebook.com",
        hashed_password=hash_password("foodie123"),
        full_name="DineBook Foodie",
        is_admin=True,
        default_city="Mumbai",
    )
    db.add(seed_user)
    db.flush()

    restaurant_map = {}
    for rdata in restaurants_data:
        tables_info = rdata.pop("tables")
        restaurant = Restaurant(**rdata)
        db.add(restaurant)
        db.flush()
        restaurant_map[restaurant.name] = restaurant
        for label, capacity in tables_info:
            db.add(Table(restaurant_id=restaurant.id, label=label, capacity=capacity))
    db.flush()
    print(f"Seeded {len(restaurants_data)} restaurants with tables.")

    # ──────────────────────────────────────────────
    # 3. Menu Items
    # ──────────────────────────────────────────────
    menu_data = {
        "The Golden Fork": [
            ("French Onion Soup", "Rich caramelized onion soup with gruyere crouton", 350, "Starters", True),
            ("Grilled Lamb Chops", "Herb-crusted lamb with rosemary jus", 850, "Mains", False),
            ("Mushroom Risotto", "Arborio rice with wild mushrooms and parmesan", 650, "Mains", True),
            ("Tiramisu", "Classic Italian coffee-flavored dessert", 400, "Desserts", True),
        ],
        "Spice Garden": [
            ("Paneer Tikka", "Smoky cottage cheese cubes with mint chutney", 280, "Starters", True),
            ("Dal Makhani", "Slow-cooked black lentils in creamy tomato gravy", 320, "Mains", True),
            ("Butter Chicken", "Tender chicken in rich tomato-butter sauce", 380, "Mains", False),
            ("Mango Lassi", "Creamy yogurt smoothie with Alphonso mango", 150, "Drinks", True),
        ],
        "Sakura House": [
            ("Edamame", "Steamed soybeans with sea salt", 250, "Starters", True),
            ("Salmon Sashimi", "12 pieces of fresh Norwegian salmon", 850, "Starters", False),
            ("Chicken Katsu Curry", "Crispy breaded chicken with Japanese curry", 650, "Mains", False),
            ("Matcha Cheesecake", "Creamy green tea cheesecake", 420, "Desserts", True),
        ],
        "La Piazza": [
            ("Bruschetta Trio", "Tomato basil, mushroom truffle, olive tapenade", 350, "Starters", True),
            ("Margherita Pizza", "San Marzano tomatoes, fresh mozzarella, basil", 450, "Mains", True),
            ("Spaghetti Carbonara", "Guanciale, pecorino, egg, black pepper", 520, "Mains", False),
            ("Panna Cotta", "Vanilla bean cream with berry compote", 350, "Desserts", True),
        ],
        "Dragon Wok": [
            ("Veg Spring Rolls", "Crispy rolls stuffed with cabbage and carrots", 180, "Starters", True),
            ("Chicken Manchurian", "Indo-Chinese classic in spicy brown sauce", 320, "Mains", False),
            ("Hakka Noodles", "Stir-fried noodles with vegetables and soy", 260, "Mains", True),
            ("Kung Pao Prawns", "Sichuan-style prawns with peanuts and chili", 420, "Mains", False),
        ],
        "Dosa Republic": [
            ("Medu Vada", "Crispy lentil fritters with sambar and chutney", 120, "Starters", True),
            ("Masala Dosa", "Crispy crepe with spiced potato filling", 160, "Mains", True),
            ("Chettinad Chicken", "Fiery South Indian chicken curry", 280, "Mains", False),
            ("Filter Coffee", "Authentic South Indian drip coffee", 80, "Drinks", True),
        ],
        "The Burger Barn": [
            ("Loaded Nachos", "Tortilla chips with cheese, jalapenos, salsa", 280, "Starters", True),
            ("Classic Smash Burger", "Double patty, American cheese, pickles, sauce", 380, "Mains", False),
            ("Veggie Beyond Burger", "Plant-based patty with all the fixings", 420, "Mains", True),
            ("Oreo Milkshake", "Thick shake with crushed Oreos and cream", 250, "Drinks", True),
        ],
        "Mezze & More": [
            ("Hummus & Pita", "Creamy chickpea dip with warm flatbread", 280, "Starters", True),
            ("Falafel Platter", "Crispy chickpea fritters with tahini sauce", 320, "Starters", True),
            ("Chicken Shawarma Wrap", "Spiced chicken, garlic sauce, pickled turnips", 380, "Mains", False),
            ("Baklava", "Layered filo pastry with nuts and honey syrup", 250, "Desserts", True),
        ],
    }
    menu_count = 0
    for rname, items in menu_data.items():
        r = restaurant_map[rname]
        for i, (item_name, desc, price, category, is_veg) in enumerate(items):
            db.add(MenuItem(
                restaurant_id=r.id, name=item_name, description=desc,
                price=price, category=category, is_vegetarian=is_veg,
                is_available=True, sort_order=i,
            ))
            menu_count += 1
    db.flush()
    print(f"Seeded {menu_count} menu items.")

    # ──────────────────────────────────────────────
    # 4. Sample Reviews
    # ──────────────────────────────────────────────
    reviews_data = {
        "The Golden Fork": [
            (5, "Absolutely stunning experience. The lamb chops were perfectly cooked."),
            (4, "Great food and elegant setting. The risotto was creamy and flavorful."),
        ],
        "Spice Garden": [
            (4, "Best butter chicken in Mumbai. The naan is freshly baked."),
            (5, "A true North Indian gem. The biryani was aromatic and perfectly layered."),
        ],
        "Sakura House": [
            (5, "The omakase experience was extraordinary. Freshest sashimi in the city."),
            (4, "Excellent sushi quality. Slightly pricey but absolutely worth it."),
        ],
        "La Piazza": [
            (4, "The wood-fired margherita pizza is perfection. Feels like little Italy."),
            (3, "Good food but the place gets very loud on weekends."),
        ],
        "Dragon Wok": [
            (4, "Manchurian and Hakka noodles are absolutely addictive. Great value."),
            (3, "Decent Indo-Chinese food. The spring rolls were crispy."),
        ],
        "Dosa Republic": [
            (5, "The masala dosa here is the gold standard. Best filter coffee in town."),
            (4, "Love coming here for breakfast. The rava idli is heavenly."),
        ],
        "The Burger Barn": [
            (4, "The smash burger is juicy and flavorful. Oreo milkshake was indulgent."),
            (3, "Good burgers but nothing mind-blowing."),
        ],
        "Mezze & More": [
            (4, "The hummus is the creamiest ever. Falafel was perfectly crispy."),
            (5, "Lamb kofta skewers were incredible. Turkish coffee is strong and aromatic."),
        ],
    }
    review_count = 0
    for rname, reviews in reviews_data.items():
        r = restaurant_map[rname]
        for rating, comment in reviews:
            db.add(Review(restaurant_id=r.id, user_id=seed_user.id, rating=rating, comment=comment))
            review_count += 1
    db.flush()
    print(f"Seeded {review_count} reviews.")

    db.commit()
    print("All seed data committed successfully.")
    db.close()
