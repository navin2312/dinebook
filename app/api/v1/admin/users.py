from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.api.v1.admin.dashboard import require_admin

router = APIRouter(prefix="/admin/users", tags=["admin"])


@router.get("/")
def list_users(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    users = db.query(User).order_by(User.id).all()
    return {"users": [
        {
            "id": u.id, "email": u.email, "full_name": u.full_name,
            "is_admin": u.is_admin, "created_at": u.created_at,
        }
        for u in users
    ]}


@router.patch("/{uid}/toggle-admin")
def toggle_admin(uid: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    user = db.query(User).filter(User.id == uid).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.id == admin.id:
        raise HTTPException(status_code=400, detail="Cannot change your own admin status")
    user.is_admin = not user.is_admin
    db.commit()
    return {"message": f"Admin status {'granted' if user.is_admin else 'revoked'}", "user_id": user.id}
