import os
import logging
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.middleware import RequestLoggingMiddleware
from app.api.v1 import router as v1_router, compat_router

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

app = FastAPI(title="DineBook - Restaurant Reservation Platform")

# ── Middleware ────────────────────────────────────────
app.add_middleware(RequestLoggingMiddleware)

# ── Static files ─────────────────────────────────────
STATIC_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# ── API v1 routes (new canonical paths) ──────────────
app.include_router(v1_router)

# ── Backwards-compatible routes (no prefix) ──────────
# Keeps /auth/*, /restaurants/*, /reservations/*, /reviews etc. working
# for the existing frontend.
app.include_router(compat_router)


# ── Pages ────────────────────────────────────────────
@app.get("/")
def index():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


@app.get("/health")
def health():
    return {"status": "ok"}
