import re
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.models import User, BlogPost
from app.auth import get_current_user

router = APIRouter(prefix="/blog", tags=["blog"])


class BlogCreate(BaseModel):
    title: str
    content: str
    cover_image_url: str | None = None


@router.get("")
def list_posts(limit: int = Query(20), offset: int = Query(0), db: Session = Depends(get_db)):
    query = db.query(BlogPost).filter(BlogPost.is_published == True)
    total = query.count()
    posts = query.order_by(BlogPost.published_at.desc()).offset(offset).limit(limit).all()
    return {"posts": [{"id": p.id, "title": p.title, "slug": p.slug, "cover_image_url": p.cover_image_url, "published_at": p.published_at, "author": p.author.full_name if p.author else "Unknown"} for p in posts], "total": total}


@router.get("/{slug}")
def get_post(slug: str, db: Session = Depends(get_db)):
    post = db.query(BlogPost).filter(BlogPost.slug == slug, BlogPost.is_published == True).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return {"post": {"id": post.id, "title": post.title, "slug": post.slug, "content": post.content, "cover_image_url": post.cover_image_url, "published_at": post.published_at, "author": post.author.full_name if post.author else "Unknown"}}


@router.post("", status_code=201)
def create_post(data: BlogCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin only")
    slug = re.sub(r'[^a-z0-9]+', '-', data.title.lower()).strip('-')
    post = BlogPost(author_id=current_user.id, title=data.title, slug=slug, content=data.content, cover_image_url=data.cover_image_url, is_published=True, published_at=datetime.utcnow())
    db.add(post)
    db.commit()
    db.refresh(post)
    return {"post": {"id": post.id, "slug": post.slug}}
