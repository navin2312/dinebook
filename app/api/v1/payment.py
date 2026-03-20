import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.models import User, Payment, Reservation
from app.auth import get_current_user

router = APIRouter(prefix="/payment", tags=["payment"])


class PaymentInitiate(BaseModel):
    reservation_id: int
    amount: float


class PaymentConfirm(BaseModel):
    order_id: str


@router.post("/initiate")
def initiate_payment(data: PaymentInitiate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    reservation = db.query(Reservation).filter(Reservation.id == data.reservation_id).first()
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    order_id = f"mock_{uuid.uuid4().hex[:12]}"
    payment = Payment(reservation_id=data.reservation_id, user_id=current_user.id, amount=data.amount, gateway_reference=order_id, status="pending")
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return {"order_id": order_id, "amount": data.amount, "currency": "INR", "payment_id": payment.id}


@router.post("/confirm")
def confirm_payment(data: PaymentConfirm, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    payment = db.query(Payment).filter(Payment.gateway_reference == data.order_id, Payment.user_id == current_user.id).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    payment.status = "completed"
    db.commit()
    return {"message": "Payment confirmed", "status": "completed"}
