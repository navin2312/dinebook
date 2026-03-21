# DineBook

A full-stack restaurant discovery and booking platform.

---

## Features

### Browse & Search
- Search restaurants by name, cuisine, or city
- Filter by price range, rating, and availability
- Curated collections and featured restaurants
- City-based discovery with geolocation support
- Personalized recommendations

### Restaurant Details
- Photo galleries with captions
- Full menu with categories, prices, and dietary labels (vegetarian)
- Operating hours, address, and map coordinates
- Dynamic pricing rules based on day/time
- Restaurant events and ticketed experiences

### Booking System
- Real-time table availability with WebSocket slot updates
- Party size selection and time-slot booking
- Group bookings with invite codes and guest management
- Waitlist with automatic notifications when slots open
- Booking reminders via email
- No-show tracking and penalty system

### Reviews & Ratings
- Star ratings and written reviews
- Review photo uploads
- Aggregate rating and review count per restaurant

### User Profile
- JWT-based authentication (register, login, token refresh)
- OAuth account linking
- Profile management (avatar, phone, bio, default city)
- Booking history and upcoming reservations
- Wishlist / saved restaurants
- Achievement badges (e.g., review milestones, booking streaks)
- Referral program with unique referral codes

### Admin Dashboard
- Analytics and reporting
- Restaurant CRUD management
- User management
- Dynamic pricing and commission configuration
- Audit logging for all admin actions

### Monetization
- Loyalty points program with tiered accounts (bronze, silver, gold)
- Promo codes with configurable discount types, limits, and validity
- Subscription plans (monthly/yearly) with feature gating
- Payment processing (mock Razorpay integration)
- Commission management per restaurant

### Content
- Blog posts with cover images and publishing workflow
- Social sharing (restaurant and booking links)
- Push notification subscriptions

### Progressive Web App (PWA)
- Web app manifest for install-to-home-screen
- Standalone display mode
- Responsive mobile-first design

### Other
- Dark mode support
- Internationalization (i18n) with English and Hindi locales
- Rate limiting (configurable per endpoint)
- Security headers (X-Content-Type-Options, X-Frame-Options, XSS protection)
- Request logging middleware
- Redis caching layer
- Multi-stage Docker build with non-root user

---

## Tech Stack

| Layer         | Technology                      |
|---------------|---------------------------------|
| Backend       | FastAPI 0.115, Python 3.12      |
| Database      | PostgreSQL 16 (Alpine)          |
| Cache         | Redis 7 (Alpine)                |
| ORM           | SQLAlchemy 2.0                  |
| Migrations    | Alembic 1.14                    |
| Auth          | JWT (python-jose) + passlib/bcrypt |
| Validation    | Pydantic 2.10                   |
| Frontend      | Vanilla JS SPA                  |
| Email         | aiosmtplib + Jinja2 templates   |
| Scheduling    | APScheduler                     |
| Real-time     | WebSockets                      |
| Rate Limiting | SlowAPI                         |
| Containerization | Docker Compose              |
| Testing       | pytest + pytest-cov + httpx     |

---

## Quick Start

```bash
# Clone the repository
git clone <repo-url> dinebook
cd dinebook

# Start all services (PostgreSQL, Redis, App)
docker compose up --build -d

# The app runs migrations and seeds demo data automatically.
# Visit the application:
open http://localhost:3000
```

### Default Credentials

| Email                  | Password    | Role  |
|------------------------|-------------|-------|
| foodie@dinebook.com    | foodie123   | Admin |

---

## Environment Variables

The application is configured via environment variables. Defaults are provided for local development.

| Variable                   | Default                                          | Description                          |
|----------------------------|--------------------------------------------------|--------------------------------------|
| `DATABASE_URL`             | `postgresql://hms:hms_password@localhost:5432/hms`| PostgreSQL connection string         |
| `DATABASE_URL_REPLICA`     | *(empty)*                                        | Read-replica connection (optional)   |
| `REDIS_URL`                | `redis://localhost:6379/0`                       | Redis connection string              |
| `SECRET_KEY`               | *(random on startup)*                            | JWT signing key                      |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60`                                          | JWT token lifetime in minutes        |
| `UPLOAD_DIR`               | `./uploads`                                      | File upload directory                |
| `SMTP_HOST`                | *(empty)*                                        | SMTP server hostname                 |
| `SMTP_PORT`                | `587`                                            | SMTP server port                     |
| `SMTP_USER`                | *(empty)*                                        | SMTP username                        |
| `SMTP_PASS`                | *(empty)*                                        | SMTP password                        |
| `FROM_EMAIL`               | `noreply@dinebook.local`                         | Sender email address                 |
| `RATE_LIMIT_DEFAULT`       | `60/minute`                                      | Default rate limit                   |
| `RATE_LIMIT_AUTH`          | `10/minute`                                      | Auth endpoint rate limit             |
| `CORS_ORIGINS`             | `*`                                              | Allowed CORS origins (comma-separated)|
| `DB_POOL_SIZE`             | `10`                                             | SQLAlchemy connection pool size      |
| `DB_MAX_OVERFLOW`          | `20`                                             | SQLAlchemy max overflow connections  |
| `LOG_LEVEL`                | `INFO`                                           | Logging level                        |

---

## Project Structure

```
dinebook/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Settings (env vars)
│   ├── database.py             # SQLAlchemy engine & session
│   ├── models.py               # All ORM models
│   ├── schemas.py              # Pydantic request/response schemas
│   ├── auth.py                 # JWT utilities
│   ├── cache.py                # Redis caching helpers
│   ├── middleware.py           # Request logging middleware
│   ├── email.py                # Email sending (aiosmtplib)
│   ├── upload.py               # File upload handling
│   ├── services/               # Business logic layer
│   │   ├── booking_service.py
│   │   ├── review_service.py
│   │   └── restaurant_service.py
│   ├── email_templates/        # Jinja2 email templates
│   └── api/v1/                 # API route modules
│       ├── auth.py             # Register, login, token refresh
│       ├── restaurants.py      # Browse, search, detail
│       ├── reservations.py     # Create, cancel, list bookings
│       ├── reviews.py          # CRUD reviews with photos
│       ├── profile.py          # User profile management
│       ├── wishlist.py         # Save/unsave restaurants
│       ├── menu.py             # Restaurant menus
│       ├── cities.py           # City listing
│       ├── cuisines.py         # Cuisine listing
│       ├── collections.py      # Curated collections
│       ├── waitlist.py         # Waitlist management
│       ├── group.py            # Group bookings
│       ├── loyalty.py          # Loyalty points & tiers
│       ├── promo.py            # Promo code validation
│       ├── payment.py          # Payment processing
│       ├── subscription.py     # Subscription plans
│       ├── referral.py         # Referral program
│       ├── badges.py           # User achievement badges
│       ├── notifications.py    # Push subscriptions
│       ├── recommendations.py  # Personalized suggestions
│       ├── share.py            # Social sharing
│       ├── blog.py             # Blog posts
│       ├── events.py           # Restaurant events
│       ├── upload.py           # Image uploads
│       └── admin/              # Admin-only endpoints
│           ├── dashboard.py    # Analytics
│           ├── restaurants.py  # Restaurant management
│           ├── users.py        # User management
│           └── pricing.py      # Dynamic pricing & commissions
├── alembic/                    # Database migrations
├── static/
│   ├── index.html              # SPA entry point
│   ├── app.js                  # Frontend application
│   ├── style.css               # Styles (dark mode support)
│   ├── manifest.json           # PWA manifest
│   ├── locales/                # i18n translations (en, hi)
│   └── icons/                  # App icons
├── tests/                      # Test suite
│   ├── conftest.py             # Fixtures & test database setup
│   ├── test_auth.py
│   ├── test_restaurants.py
│   ├── test_reservations.py
│   ├── test_reviews.py
│   └── test_health.py
├── uploads/                    # User-uploaded files (volume-mounted)
├── seed.py                     # Demo data seeder
├── docker-compose.yml          # Full stack orchestration
├── Dockerfile                  # Multi-stage production build
├── requirements.txt            # Python dependencies
├── pytest.ini                  # Test configuration
└── alembic.ini                 # Alembic configuration
```

---

## API Documentation

Once the application is running, interactive API docs are available at:

- **Swagger UI** -- [http://localhost:3000/docs](http://localhost:3000/docs)
- **ReDoc** -- [http://localhost:3000/redoc](http://localhost:3000/redoc)

All API routes are versioned under `/api/v1/`. Backwards-compatible unversioned routes are also available.

---

## Running Tests

```bash
# Run the full test suite with coverage
pytest

# Run a specific test file
pytest tests/test_auth.py

# Run with verbose output
pytest -v --tb=long
```

Test configuration is in `pytest.ini`. Coverage is reported for the `app/` package by default.

---

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
