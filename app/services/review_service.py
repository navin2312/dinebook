from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from fastapi import HTTPException
from app.models import Restaurant, Review
from app.schemas import ReviewCreate


def create_review(db: Session, data: ReviewCreate, user_id: int):
    existing = db.query(Review).filter(
        Review.restaurant_id == data.restaurant_id,
        Review.user_id == user_id,
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="You have already reviewed this restaurant")

    restaurant = db.query(Restaurant).filter(Restaurant.id == data.restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    review = Review(
        restaurant_id=data.restaurant_id,
        user_id=user_id,
        rating=data.rating,
        comment=data.comment,
    )
    db.add(review)
    db.flush()

    avg_rating = db.query(func.avg(Review.rating)).filter(
        Review.restaurant_id == data.restaurant_id
    ).scalar()
    count = db.query(func.count(Review.id)).filter(
        Review.restaurant_id == data.restaurant_id
    ).scalar()

    restaurant.rating = round(float(avg_rating), 1)
    restaurant.rating_count = count

    db.commit()
    db.refresh(review)
    return review


def get_reviews(db: Session, restaurant_id: int, limit: int = 20, offset: int = 0, sort_by: str = "newest"):
    query = db.query(Review).filter(Review.restaurant_id == restaurant_id)
    total = query.count()

    if sort_by == "highest":
        query = query.order_by(Review.rating.desc(), Review.created_at.desc())
    elif sort_by == "lowest":
        query = query.order_by(Review.rating.asc(), Review.created_at.desc())
    else:  # newest
        query = query.order_by(Review.created_at.desc())

    reviews = (
        query.options(joinedload(Review.user))
        .offset(offset)
        .limit(limit)
        .all()
    )
    return reviews, total
