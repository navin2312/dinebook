import json
from datetime import datetime
from app.database import SessionLocal, engine, Base
from app.models import (
    Restaurant, Table, Review, User,
    City, RestaurantPhoto, MenuItem,
    Collection, CollectionRestaurant,
    Badge, SubscriptionPlan, PromoCode,
)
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
    # 2. Restaurants (with lat/lng)
    # ──────────────────────────────────────────────
    restaurants_data = [
        {
            "name": "The Golden Fork",
            "cuisine": "Continental",
            "description": "A fine-dining experience with European classics and a modern twist. Perfect for special occasions.",
            "address": "12, Linking Road, Bandra West",
            "city": "Mumbai",
            "image_url": "https://picsum.photos/seed/golden-fork/800/400",
            "rating": 4.5,
            "rating_count": 23,
            "price_range": 3,
            "discount_percent": 20,
            "opening_time": "12:00",
            "closing_time": "23:00",
            "latitude": 19.0596,
            "longitude": 72.8295,
            "tables": [
                ("Table 1", 2), ("Table 2", 2), ("Table 3", 4), ("Table 4", 4),
                ("Table 5", 6), ("Patio A", 4), ("Patio B", 8), ("Private Room", 12),
            ],
        },
        {
            "name": "Spice Garden",
            "cuisine": "North Indian",
            "description": "Authentic North Indian flavors with rich curries, tandoori specialties, and freshly baked naan.",
            "address": "45, Hill Road, Bandra West",
            "city": "Mumbai",
            "image_url": "https://picsum.photos/seed/spice-garden/800/400",
            "rating": 4.2,
            "rating_count": 45,
            "price_range": 2,
            "discount_percent": 15,
            "opening_time": "11:00",
            "closing_time": "23:00",
            "latitude": 19.0544,
            "longitude": 72.8268,
            "tables": [
                ("Table 1", 2), ("Table 2", 2), ("Table 3", 4),
                ("Table 4", 4), ("Table 5", 6), ("Family Table", 8),
            ],
        },
        {
            "name": "Sakura House",
            "cuisine": "Japanese",
            "description": "Premium Japanese dining with fresh sushi, sashimi, ramen, and an exclusive omakase experience.",
            "address": "7, Turner Road, Bandra West",
            "city": "Mumbai",
            "image_url": "https://picsum.photos/seed/sakura-house/800/400",
            "rating": 4.7,
            "rating_count": 18,
            "price_range": 4,
            "discount_percent": 0,
            "opening_time": "12:00",
            "closing_time": "22:30",
            "latitude": 19.0590,
            "longitude": 72.8310,
            "tables": [
                ("Sushi Bar 1", 2), ("Sushi Bar 2", 2), ("Tatami Room A", 4),
                ("Tatami Room B", 4), ("Private Dining", 6), ("Chef's Table", 8),
            ],
        },
        {
            "name": "La Piazza",
            "cuisine": "Italian",
            "description": "Wood-fired pizzas, handmade pasta, and classic Italian wines in a cozy trattoria setting.",
            "address": "23, Waterfield Road, Bandra West",
            "city": "Mumbai",
            "image_url": "https://picsum.photos/seed/la-piazza/800/400",
            "rating": 4.3,
            "rating_count": 34,
            "price_range": 3,
            "discount_percent": 10,
            "opening_time": "12:00",
            "closing_time": "23:00",
            "latitude": 19.0612,
            "longitude": 72.8358,
            "tables": [
                ("Window Seat 1", 2), ("Window Seat 2", 2), ("Table 3", 4),
                ("Table 4", 4), ("Garden Table", 6), ("Party Table", 10),
            ],
        },
        {
            "name": "Dragon Wok",
            "cuisine": "Chinese",
            "description": "Indo-Chinese favorites and authentic Sichuan dishes. Famous for Manchurian and Hakka noodles.",
            "address": "89, S.V. Road, Andheri West",
            "city": "Mumbai",
            "image_url": "https://picsum.photos/seed/dragon-wok/800/400",
            "rating": 4.0,
            "rating_count": 56,
            "price_range": 2,
            "discount_percent": 25,
            "opening_time": "11:30",
            "closing_time": "23:30",
            "latitude": 19.1197,
            "longitude": 72.8464,
            "tables": [
                ("Table 1", 2), ("Table 2", 2), ("Table 3", 4), ("Table 4", 4),
                ("Round Table", 6), ("Banquet Hall", 12),
            ],
        },
        {
            "name": "Dosa Republic",
            "cuisine": "South Indian",
            "description": "Crispy dosas, fluffy idlis, and aromatic filter coffee. A South Indian breakfast paradise.",
            "address": "15, Linking Road, Andheri West",
            "city": "Mumbai",
            "image_url": "https://picsum.photos/seed/dosa-republic/800/400",
            "rating": 4.4,
            "rating_count": 72,
            "price_range": 1,
            "discount_percent": 30,
            "opening_time": "07:00",
            "closing_time": "22:00",
            "latitude": 19.1283,
            "longitude": 72.8361,
            "tables": [
                ("Table 1", 2), ("Table 2", 2), ("Table 3", 4),
                ("Table 4", 4), ("Family Table", 6),
            ],
        },
        {
            "name": "The Burger Barn",
            "cuisine": "American",
            "description": "Gourmet burgers, loaded fries, and thick milkshakes. Casual dining at its best.",
            "address": "33, Carter Road, Bandra West",
            "city": "Mumbai",
            "image_url": "https://picsum.photos/seed/burger-barn/800/400",
            "rating": 3.9,
            "rating_count": 41,
            "price_range": 2,
            "discount_percent": 0,
            "opening_time": "11:00",
            "closing_time": "23:00",
            "latitude": 19.0640,
            "longitude": 72.8235,
            "tables": [
                ("Booth 1", 2), ("Booth 2", 2), ("Booth 3", 4),
                ("Booth 4", 4), ("Outdoor 1", 6), ("Party Zone", 10),
            ],
        },
        {
            "name": "Mezze & More",
            "cuisine": "Mediterranean",
            "description": "Hummus, falafel, shawarma, and grilled meats. A taste of the Mediterranean coast.",
            "address": "5, Pali Hill, Bandra West",
            "city": "Mumbai",
            "image_url": "https://picsum.photos/seed/mezze-more/800/400",
            "rating": 4.1,
            "rating_count": 29,
            "price_range": 3,
            "discount_percent": 10,
            "opening_time": "12:00",
            "closing_time": "23:00",
            "latitude": 19.0635,
            "longitude": 72.8280,
            "tables": [
                ("Terrace 1", 2), ("Terrace 2", 2), ("Indoor 1", 4),
                ("Indoor 2", 4), ("Lounge", 6), ("Private Dining", 8),
            ],
        },
    ]

    # Create a dummy user for seed reviews
    seed_user = User(
        email="foodie@dinebook.com",
        hashed_password=hash_password("foodie123"),
        full_name="DineBook Foodie",
        is_admin=True,
        default_city="Mumbai",
        referral_code="FOODIE2026",
    )
    db.add(seed_user)
    db.flush()

    # Build a name->object map so we can reference restaurants later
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
    # 3. Restaurant Photos (3-4 per restaurant)
    # ──────────────────────────────────────────────
    photo_slugs = {
        "The Golden Fork":  "golden-fork",
        "Spice Garden":     "spice-garden",
        "Sakura House":     "sakura-house",
        "La Piazza":        "la-piazza",
        "Dragon Wok":       "dragon-wok",
        "Dosa Republic":    "dosa-republic",
        "The Burger Barn":  "burger-barn",
        "Mezze & More":     "mezze-more",
    }
    photo_captions = [
        ["Interior ambiance", "Signature dish", "Outdoor seating", "Bar area"],
        ["Tandoori platter", "Cozy interiors", "Chef special"],
        ["Sushi counter", "Tatami room", "Omakase set", "Sake collection"],
        ["Wood-fired pizza oven", "Pasta station", "Wine cellar"],
        ["Dim sum basket", "Wok station", "Private dining room", "Dragon decor"],
        ["Dosa spread", "Filter coffee corner", "Breakfast setup"],
        ["Burger stack", "Milkshake bar", "Outdoor deck", "Neon signage"],
        ["Mezze platter", "Terrace view", "Shawarma grill"],
    ]
    photo_count = 0
    for (name, slug), captions in zip(photo_slugs.items(), photo_captions):
        r = restaurant_map[name]
        for i, caption in enumerate(captions):
            db.add(RestaurantPhoto(
                restaurant_id=r.id,
                image_url=f"https://picsum.photos/seed/{slug}-{i + 1}/800/400",
                caption=caption,
                sort_order=i,
            ))
            photo_count += 1
    db.flush()
    print(f"Seeded {photo_count} restaurant photos.")

    # ──────────────────────────────────────────────
    # 4. Menu Items (4-6 per restaurant)
    # ──────────────────────────────────────────────
    menu_data = {
        "The Golden Fork": [
            ("French Onion Soup",       "Rich caramelized onion soup with gruyere crouton",   350, "Starters",  True),
            ("Grilled Lamb Chops",      "Herb-crusted lamb with rosemary jus",                850, "Mains",     False),
            ("Mushroom Risotto",        "Arborio rice with wild mushrooms and parmesan",      650, "Mains",     True),
            ("Pan-Seared Sea Bass",     "With saffron beurre blanc and asparagus",            950, "Mains",     False),
            ("Tiramisu",                "Classic Italian coffee-flavored dessert",             400, "Desserts",  True),
            ("Espresso Martini",        "Vodka, coffee liqueur, fresh espresso",              550, "Drinks",    True),
        ],
        "Spice Garden": [
            ("Paneer Tikka",            "Smoky cottage cheese cubes with mint chutney",       280, "Starters",  True),
            ("Dal Makhani",             "Slow-cooked black lentils in creamy tomato gravy",   320, "Mains",     True),
            ("Butter Chicken",          "Tender chicken in rich tomato-butter sauce",          380, "Mains",     False),
            ("Biryani Hyderabadi",      "Fragrant basmati rice layered with spiced meat",     420, "Mains",     False),
            ("Gulab Jamun",             "Deep-fried milk dumplings in rose syrup",            180, "Desserts",  True),
            ("Mango Lassi",             "Creamy yogurt smoothie with Alphonso mango",         150, "Drinks",    True),
        ],
        "Sakura House": [
            ("Edamame",                 "Steamed soybeans with sea salt",                     250, "Starters",  True),
            ("Salmon Sashimi",          "12 pieces of fresh Norwegian salmon",                850, "Starters",  False),
            ("Chicken Katsu Curry",     "Crispy breaded chicken with Japanese curry",         650, "Mains",     False),
            ("Vegetable Tempura",       "Lightly battered seasonal vegetables",               450, "Mains",     True),
            ("Matcha Cheesecake",       "Creamy green tea cheesecake",                        420, "Desserts",  True),
            ("Sake Flight",             "Three premium sake varieties",                       750, "Drinks",    True),
        ],
        "La Piazza": [
            ("Bruschetta Trio",         "Tomato basil, mushroom truffle, olive tapenade",     350, "Starters",  True),
            ("Margherita Pizza",        "San Marzano tomatoes, fresh mozzarella, basil",      450, "Mains",     True),
            ("Spaghetti Carbonara",     "Guanciale, pecorino, egg, black pepper",             520, "Mains",     False),
            ("Penne Arrabbiata",        "Spicy tomato sauce with garlic and chili",           400, "Mains",     True),
            ("Panna Cotta",             "Vanilla bean cream with berry compote",              350, "Desserts",  True),
        ],
        "Dragon Wok": [
            ("Veg Spring Rolls",        "Crispy rolls stuffed with cabbage and carrots",      180, "Starters",  True),
            ("Chicken Manchurian",      "Indo-Chinese classic in spicy brown sauce",          320, "Mains",     False),
            ("Hakka Noodles",           "Stir-fried noodles with vegetables and soy",         260, "Mains",     True),
            ("Kung Pao Prawns",         "Sichuan-style prawns with peanuts and chili",        420, "Mains",     False),
            ("Honey Noodles with Ice Cream", "Crispy noodles drizzled with honey",            220, "Desserts",  True),
        ],
        "Dosa Republic": [
            ("Medu Vada",               "Crispy lentil fritters with sambar and chutney",     120, "Starters",  True),
            ("Masala Dosa",             "Crispy crepe with spiced potato filling",            160, "Mains",     True),
            ("Rava Idli",               "Steamed semolina cakes with cashew tempering",       140, "Mains",     True),
            ("Chettinad Chicken",       "Fiery South Indian chicken curry",                   280, "Mains",     False),
            ("Payasam",                 "Creamy vermicelli pudding with cardamom",            120, "Desserts",  True),
            ("Filter Coffee",           "Authentic South Indian drip coffee",                  80, "Drinks",    True),
        ],
        "The Burger Barn": [
            ("Loaded Nachos",           "Tortilla chips with cheese, jalapenos, salsa",       280, "Starters",  True),
            ("Classic Smash Burger",    "Double patty, American cheese, pickles, sauce",      380, "Mains",     False),
            ("BBQ Bacon Burger",        "Smoky BBQ sauce, crispy bacon, onion rings",         450, "Mains",     False),
            ("Veggie Beyond Burger",    "Plant-based patty with all the fixings",             420, "Mains",     True),
            ("Brownie Sundae",          "Warm chocolate brownie with vanilla ice cream",      280, "Desserts",  True),
            ("Oreo Milkshake",          "Thick shake with crushed Oreos and cream",           250, "Drinks",    True),
        ],
        "Mezze & More": [
            ("Hummus & Pita",           "Creamy chickpea dip with warm flatbread",            280, "Starters",  True),
            ("Falafel Platter",         "Crispy chickpea fritters with tahini sauce",         320, "Starters",  True),
            ("Chicken Shawarma Wrap",   "Spiced chicken, garlic sauce, pickled turnips",      380, "Mains",     False),
            ("Grilled Lamb Kofta",      "Spiced lamb skewers with yogurt dip",               480, "Mains",     False),
            ("Baklava",                 "Layered filo pastry with nuts and honey syrup",      250, "Desserts",  True),
            ("Turkish Coffee",          "Strong, aromatic coffee with cardamom",              180, "Drinks",    True),
        ],
    }
    menu_count = 0
    for rname, items in menu_data.items():
        r = restaurant_map[rname]
        for i, (item_name, desc, price, category, is_veg) in enumerate(items):
            db.add(MenuItem(
                restaurant_id=r.id,
                name=item_name,
                description=desc,
                price=price,
                category=category,
                is_vegetarian=is_veg,
                is_available=True,
                sort_order=i,
            ))
            menu_count += 1
    db.flush()
    print(f"Seeded {menu_count} menu items.")

    # ──────────────────────────────────────────────
    # 5. Collections
    # ──────────────────────────────────────────────
    collections_data = [
        {
            "name": "Date Night Specials",
            "slug": "date-night-specials",
            "description": "Romantic restaurants perfect for a special evening out.",
            "image_url": "https://picsum.photos/seed/date-night/800/400",
            "is_featured": True,
            "restaurants": ["Sakura House", "La Piazza", "Mezze & More"],
        },
        {
            "name": "Best Discounts",
            "slug": "best-discounts",
            "description": "Top-rated restaurants with the best discount offers right now.",
            "image_url": "https://picsum.photos/seed/best-discounts/800/400",
            "is_featured": True,
            "restaurants": ["Dosa Republic", "Dragon Wok", "The Golden Fork"],
        },
        {
            "name": "Fine Dining",
            "slug": "fine-dining",
            "description": "Premium dining experiences for the discerning palate.",
            "image_url": "https://picsum.photos/seed/fine-dining/800/400",
            "is_featured": True,
            "restaurants": ["Sakura House", "The Golden Fork", "La Piazza"],
        },
    ]
    for cdata in collections_data:
        r_names = cdata.pop("restaurants")
        collection = Collection(**cdata)
        db.add(collection)
        db.flush()
        for i, rname in enumerate(r_names):
            db.add(CollectionRestaurant(
                collection_id=collection.id,
                restaurant_id=restaurant_map[rname].id,
                sort_order=i,
            ))
    db.flush()
    print(f"Seeded {len(collections_data)} collections.")

    # ──────────────────────────────────────────────
    # 6. Badges
    # ──────────────────────────────────────────────
    badges_data = [
        {"name": "First Bite",     "slug": "first-bite",     "description": "Made your first booking",             "icon": "utensils",  "criteria_type": "bookings",       "criteria_value": 1},
        {"name": "Regular",        "slug": "regular",        "description": "Completed 5 bookings",                "icon": "calendar",  "criteria_type": "bookings",       "criteria_value": 5},
        {"name": "Foodie",         "slug": "foodie",         "description": "Completed 10 bookings",               "icon": "award",     "criteria_type": "bookings",       "criteria_value": 10},
        {"name": "Food Critic",    "slug": "food-critic",    "description": "Written 5 reviews",                   "icon": "pen",       "criteria_type": "reviews",        "criteria_value": 5},
        {"name": "Elite Reviewer", "slug": "elite-reviewer", "description": "Written 20 reviews",                  "icon": "star",      "criteria_type": "reviews",        "criteria_value": 20},
        {"name": "Loyal Member",   "slug": "loyal-member",   "description": "Earned 1000 loyalty points",          "icon": "gem",       "criteria_type": "loyalty_points", "criteria_value": 1000},
    ]
    for b in badges_data:
        db.add(Badge(**b))
    db.flush()
    print(f"Seeded {len(badges_data)} badges.")

    # ──────────────────────────────────────────────
    # 7. Subscription Plans
    # ──────────────────────────────────────────────
    plans_data = [
        {
            "name": "Free",
            "slug": "free",
            "price_monthly": 0,
            "price_yearly": 0,
            "features_json": json.dumps({
                "max_bookings_per_month": 5,
                "priority_seating": False,
                "free_cancellation": False,
                "loyalty_multiplier": 1.0,
                "description": "Basic access with up to 5 bookings per month.",
            }),
        },
        {
            "name": "DineBook Plus",
            "slug": "dinebook-plus",
            "price_monthly": 199,
            "price_yearly": 1999,
            "features_json": json.dumps({
                "max_bookings_per_month": 20,
                "priority_seating": True,
                "free_cancellation": True,
                "loyalty_multiplier": 1.5,
                "description": "Priority seating, free cancellations, and 1.5x loyalty points.",
            }),
        },
        {
            "name": "DineBook Pro",
            "slug": "dinebook-pro",
            "price_monthly": 499,
            "price_yearly": 4999,
            "features_json": json.dumps({
                "max_bookings_per_month": -1,
                "priority_seating": True,
                "free_cancellation": True,
                "loyalty_multiplier": 2.0,
                "exclusive_events": True,
                "concierge_support": True,
                "description": "Unlimited bookings, 2x loyalty points, exclusive events, and concierge support.",
            }),
        },
    ]
    for p in plans_data:
        db.add(SubscriptionPlan(**p))
    db.flush()
    print(f"Seeded {len(plans_data)} subscription plans.")

    # ──────────────────────────────────────────────
    # 8. Promo Codes
    # ──────────────────────────────────────────────
    promos_data = [
        {
            "code": "WELCOME20",
            "description": "20% off your first booking",
            "discount_type": "percent",
            "discount_value": 20,
            "min_order_value": 500,
            "max_uses": None,
            "valid_from": datetime(2026, 1, 1),
            "valid_until": datetime(2026, 12, 31),
        },
        {
            "code": "FLAT100",
            "description": "Flat Rs.100 off on any booking",
            "discount_type": "flat",
            "discount_value": 100,
            "min_order_value": 300,
            "max_uses": None,
            "valid_from": datetime(2026, 1, 1),
            "valid_until": datetime(2026, 12, 31),
        },
        {
            "code": "DINE50",
            "description": "50% off — limited to 5 uses only!",
            "discount_type": "percent",
            "discount_value": 50,
            "min_order_value": 1000,
            "max_uses": 5,
            "valid_from": datetime(2026, 1, 1),
            "valid_until": datetime(2026, 12, 31),
        },
    ]
    for p in promos_data:
        db.add(PromoCode(**p))
    db.flush()
    print(f"Seeded {len(promos_data)} promo codes.")

    # ──────────────────────────────────────────────
    # 9. Sample Reviews (2-3 per restaurant)
    # ──────────────────────────────────────────────
    reviews_data = {
        "The Golden Fork": [
            (5, "Absolutely stunning experience. The lamb chops were perfectly cooked and the ambiance was top-notch. Will definitely come back for special occasions."),
            (4, "Great food and elegant setting. The risotto was creamy and flavorful. Service could be slightly faster during peak hours."),
            (4, "Loved the pan-seared sea bass. The wine pairing recommendation from the sommelier was spot on."),
        ],
        "Spice Garden": [
            (4, "Best butter chicken I have had in Mumbai. The naan is freshly baked and the dal makhani is rich and comforting."),
            (5, "A true North Indian gem. The biryani was aromatic and perfectly layered. The mango lassi was a delightful finish."),
        ],
        "Sakura House": [
            (5, "The omakase experience was extraordinary. Each course was a work of art. The freshest sashimi in the city."),
            (5, "Authentic Japanese dining at its finest. The tatami rooms add a beautiful touch. Matcha cheesecake is a must-try."),
            (4, "Excellent sushi quality. Slightly pricey but absolutely worth it for the quality and presentation."),
        ],
        "La Piazza": [
            (4, "The wood-fired margherita pizza is perfection — crispy base, tangy sauce, fresh basil. Feels like little Italy in Bandra."),
            (4, "Wonderful pasta and great wine selection. The bruschetta trio is a fantastic way to start the meal."),
            (3, "Good food but the place gets very loud on weekends. The panna cotta was divine though."),
        ],
        "Dragon Wok": [
            (4, "Manchurian and Hakka noodles are their signature for a reason — absolutely addictive. Great value for money."),
            (3, "Decent Indo-Chinese food. The spring rolls were crispy but the prawns were slightly overcooked."),
        ],
        "Dosa Republic": [
            (5, "The masala dosa here is the gold standard. Crispy, generous filling, and the sambar is to die for. Best filter coffee in town."),
            (4, "Love coming here for breakfast. The rava idli with coconut chutney is heavenly. Very affordable too."),
            (4, "Authentic South Indian flavors. The Chettinad chicken packs serious heat. Payasam is the perfect end to the meal."),
        ],
        "The Burger Barn": [
            (4, "The smash burger is juicy and flavorful. Loaded nachos are a great starter. Oreo milkshake was thick and indulgent."),
            (3, "Good burgers but nothing mind-blowing. The Beyond Burger was surprisingly good for a veggie option."),
        ],
        "Mezze & More": [
            (4, "The hummus is the creamiest I have ever had. Falafel was perfectly crispy outside, soft inside. Great terrace vibes."),
            (4, "Shawarma wrap is packed with flavor. The baklava is a sweet finish that is not too heavy. Lovely Mediterranean experience."),
            (5, "Lamb kofta skewers were incredible — juicy, perfectly spiced. Turkish coffee is strong and aromatic. My new favorite spot."),
        ],
    }
    review_count = 0
    for rname, reviews in reviews_data.items():
        r = restaurant_map[rname]
        for rating, comment in reviews:
            db.add(Review(
                restaurant_id=r.id,
                user_id=seed_user.id,
                rating=rating,
                comment=comment,
            ))
            review_count += 1
    db.flush()
    print(f"Seeded {review_count} reviews.")

    # ──────────────────────────────────────────────
    # Commit everything
    # ──────────────────────────────────────────────
    db.commit()
    print("All seed data committed successfully.")
    db.close()
