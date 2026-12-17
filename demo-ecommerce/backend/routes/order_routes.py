import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from auth import get_current_user
from database import get_db
from models import CartItem, Order, OrderItem, Payment, User
from schemas import CheckoutRequest, OrderOut

router = APIRouter(prefix="/orders", tags=["Orders & Simulated Payments"])


@router.post("/checkout", response_model=OrderOut)
def checkout(
    payload: CheckoutRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cart_items = db.query(CartItem).filter(CartItem.user_id == current_user.id).all()
    if not cart_items:
        raise HTTPException(status_code=400, detail="Shopping cart is empty")

    total = sum(item.product.price * item.quantity for item in cart_items)
    order = Order(
        user_id=current_user.id,
        total_amount=round(total, 2),
        status="confirmed",
        shipping_address=payload.shipping_address,
    )
    db.add(order)
    db.flush()

    for ci in cart_items:
        db.add(
            OrderItem(
                order_id=order.id,
                product_id=ci.product_id,
                quantity=ci.quantity,
                unit_price=ci.product.price,
            )
        )
        db.delete(ci)

    payment = Payment(
        order_id=order.id,
        method=payload.payment_method,
        amount=round(total, 2),
        status="simulated_paid",
        transaction_ref=f"SIM-{uuid.uuid4().hex[:10].upper()}",
    )
    db.add(payment)
    db.commit()
    db.refresh(order)
    return order


@router.get("", response_model=List[OrderOut])
def order_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return (
        db.query(Order)
        .filter(Order.user_id == current_user.id)
        .order_by(Order.created_at.desc())
        .all()
    )


@router.get("/{order_id}", response_model=OrderOut)
def get_order_details(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if order.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this order")
    return order
