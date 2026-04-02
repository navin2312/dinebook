# DineBook

A full-stack restaurant discovery and booking platform built with FastAPI and PostgreSQL.

---

## Features

### Browse & Search
- Search restaurants by name, cuisine, or city
- Filter by price range and rating
- Sort by rating, price, or discount

### Restaurant Details
- Full menu with categories, prices, and dietary labels (veg/non-veg)
- Operating hours, address, and price range
- User reviews with star ratings

### Booking System
- Real-time table availability by date and party size
- Automatic table assignment (picks the smallest available table that fits)
- 1-hour time slot booking
- View, manage, and cancel reservations

### Reviews & Ratings
- Star ratings (1-5) with written reviews
- Aggregate rating auto-calculated on restaurant cards
- Sort reviews by newest, highest, or lowest

### User Profile
- JWT-based authentication (register & login)
- Profile management (name, phone, bio, avatar)
- Password change
- Booking history and review history

### Admin Dashboard
- Platform stats (total users, restaurants, reservations, reviews)
- Restaurant management (edit, deactivate)
- User management (toggle admin access)

---

## Tech Stack

| Layer         | Technology                         |
|---------------|------------------------------------|
| Backend       | FastAPI 0.115, Python 3.12+        |
| Database      | PostgreSQL 18                      |
| ORM           | SQLAlchemy 2.0                     |
| Auth          | JWT (python-jose) + passlib/bcrypt |
| Validation    | Pydantic 2.10                      |
| Frontend      | Vanilla JS (SPA with hash routing) |
| Rate Limiting | SlowAPI                            |

---

## Database Schema

7 tables with the following relationships:

```
USERS ──┬── has many ──► RESERVATIONS ◄── has many ──┬── TABLES
        │                                             │
        └── has many ──► REVIEWS ◄── has many ────────┤
                                                      │
                                            RESTAURANTS ──┬── has many ──► MENU_ITEMS
                                                          │
                                                          └── has many ──► TABLES

CITIES (standalone lookup table)
```

---

## Quick Start

### Prerequisites
- Python 3.12+
- PostgreSQL 18 (running locally)

### 1. Clone the repository

```bash
git clone https://github.com/navin2312/dinebook.git
cd dinebook
```

### 2. Create a virtual environment

```bash
python -m venv .venv

# On Windows (PowerShell)
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
.venv\Scripts\Activate.ps1

# On Mac/Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up the database

Create a PostgreSQL database and user:

```sql
CREATE USER hms WITH PASSWORD 'hms_password';
CREATE DATABASE hms OWNER hms;
```

### 5. Configure environment

Copy `.env.example` to `.env` and update the values:

```bash
cp .env.example .env
```

### 6. Seed demo data

```bash
python seed.py
```

### 7. Run the app

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Visit **http://localhost:8000**

### Default Credentials

| Email                  | Password    | Role  |
|------------------------|-------------|-------|
| foodie@dinebook.com    | foodie123   | Admin |

---

## Environment Variables

| Variable                     | Default                                           | Description                    |
|------------------------------|---------------------------------------------------|--------------------------------|
| `DATABASE_URL`               | `postgresql://hms:hms_password@localhost:5432/hms` | PostgreSQL connection string   |
| `SECRET_KEY`                 | *(random on startup)*                             | JWT signing key                |
| `ACCESS_TOKEN_EXPIRE_MINUTES`| `60`                                              | JWT token lifetime in minutes  |
| `CORS_ORIGINS`               | `*`                                               | Allowed CORS origins           |
| `RATE_LIMIT_DEFAULT`         | `60/minute`                                       | Default rate limit             |
| `RATE_LIMIT_AUTH`            | `10/minute`                                       | Auth endpoint rate limit       |
| `DB_POOL_SIZE`               | `10`                                              | Connection pool size           |
| `DB_MAX_OVERFLOW`            | `20`                                              | Max overflow connections       |
| `LOG_LEVEL`                  | `INFO`                                            | Logging level                  |

---

## Project Structure

```
dinebook/
├── app/
│   ├── main.py                 # App entry point, middleware, route registration
│   ├── config.py               # Settings from environment variables
│   ├── database.py             # SQLAlchemy engine, session, Base
│   ├── models.py               # 7 database table definitions
│   ├── schemas.py              # Pydantic request/response validation
│   ├── auth.py                 # JWT + password hashing utilities
│   ├── middleware.py           # Request logging middleware
│   ├── services/
│   │   ├── booking_service.py  # Table booking logic
│   │   ├── restaurant_service.py # Search, filter, availability
│   │   └── review_service.py   # Review creation + rating calculation
│   └── api/v1/
│       ├── auth.py             # Register, login, me
│       ├── restaurants.py      # Browse, detail, slots, book
│       ├── reservations.py     # My reservations, cancel, update
│       ├── reviews.py          # Write reviews
│       ├── profile.py          # Profile, password change
│       ├── cities.py           # City list for filters
│       ├── menu.py             # Restaurant menu
│       └── admin/
│           ├── dashboard.py    # Platform stats
│           ├── restaurants.py  # Manage restaurants
│           └── users.py        # Manage users
├── static/
│   ├── index.html              # SPA HTML shell
│   ├── app.js                  # Frontend JavaScript
│   ├── style.css               # Dark theme styling
│   └── locales/                # i18n translations (en, hi)
├── seed.py                     # Demo data seeder
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variable template
└── .gitignore
```

---

## API Endpoints

### Auth
| Method | Endpoint           | Description         |
|--------|--------------------|---------------------|
| POST   | `/auth/register`   | Create new account  |
| POST   | `/auth/login`      | Login, get JWT token|
| GET    | `/auth/me`         | Get current user    |

### Restaurants
| Method | Endpoint                              | Description              |
|--------|---------------------------------------|--------------------------|
| GET    | `/restaurants`                        | Search & filter          |
| GET    | `/restaurants/{id}`                   | Restaurant detail        |
| GET    | `/restaurants/{id}/available-slots`   | Check availability       |
| GET    | `/restaurants/{id}/menu`              | Get menu                 |
| GET    | `/restaurants/{id}/reviews`           | Get reviews              |
| POST   | `/restaurants/{id}/book`              | Book a table             |

### Reservations
| Method | Endpoint                    | Description            |
|--------|-----------------------------|------------------------|
| GET    | `/reservations/my`          | My reservations        |
| PATCH  | `/reservations/{id}`        | Update reservation     |
| DELETE | `/reservations/{id}`        | Cancel reservation     |

### Profile
| Method | Endpoint              | Description          |
|--------|-----------------------|----------------------|
| GET    | `/profile`            | Get profile          |
| PATCH  | `/profile`            | Update profile       |
| PUT    | `/profile/password`   | Change password      |
| GET    | `/profile/reviews`    | My reviews           |

### Reviews
| Method | Endpoint    | Description    |
|--------|-------------|----------------|
| POST   | `/reviews`  | Write a review |

### Cities
| Method | Endpoint   | Description |
|--------|------------|-------------|
| GET    | `/cities`  | List cities |

### Admin (requires admin role)
| Method | Endpoint                          | Description            |
|--------|-----------------------------------|------------------------|
| GET    | `/admin/dashboard`                | Platform stats         |
| GET    | `/admin/restaurants/`             | List all restaurants   |
| PATCH  | `/admin/restaurants/{id}`         | Edit restaurant        |
| DELETE | `/admin/restaurants/{id}`         | Deactivate restaurant  |
| GET    | `/admin/users/`                   | List all users         |
| PATCH  | `/admin/users/{id}/toggle-admin`  | Toggle admin status    |

API docs available at **http://localhost:8000/docs** (Swagger UI)

---

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
