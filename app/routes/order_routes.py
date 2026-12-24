"""Orders. Users see their own; admins see all and ship them."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import update
from sqlalchemy.orm import Session

from app.auth import current_user, require_owner
from app.database import get_db
from app.models import Order, Product, User
from app.routes.common import ItemId, Limit, Skip, dump, get_or_404, ok, page
from app.schemas import OrderCreate, OrderOut, OrderUpdate

router = APIRouter(prefix="/api/orders", tags=["Orders"])


def owned_order(
    order_id: ItemId, me: User = Depends(current_user), db: Session = Depends(get_db)
) -> Order:
    order = get_or_404(db, Order, order_id)
    require_owner(me, order.user_id)
    return order


def claim(db: Session, order: Order, new_status: str) -> None:
    """Change status only if nobody else changed it first."""
    changed = db.execute(
        update(Order)
        .where(Order.id == order.id, Order.status == order.status)
        .values(status=new_status)
    )
    if changed.rowcount != 1:
        raise HTTPException(409, "Order was changed by another request")


def restock(db: Session, order: Order) -> None:
    db.execute(
        update(Product)
        .where(Product.id == order.product_id)
        .values(stock=Product.stock + order.quantity)
    )


@router.get("")
def list_orders(
    skip: Skip = 0,
    limit: Limit = 20,
    me: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    filters = [] if me.role == "admin" else [Order.user_id == me.id]
    return page(db, Order, OrderOut, skip, limit, *filters)


@router.post("", status_code=201)
def create_order(
    body: OrderCreate, me: User = Depends(current_user), db: Session = Depends(get_db)
):
    product = get_or_404(db, Product, body.product_id)
    # One conditional UPDATE, so two buyers cannot take the same stock
    reserved = db.execute(
        update(Product)
        .where(Product.id == product.id, Product.stock >= body.quantity)
        .values(stock=Product.stock - body.quantity)
    )
    if reserved.rowcount != 1:
        raise HTTPException(409, "Insufficient stock")
    order = Order(
        user_id=me.id,
        total=round(product.price * body.quantity, 2),
        **body.model_dump()
    )
    db.add(order)
    db.commit()
    return ok(dump(OrderOut, order), "Order created")


@router.get("/{order_id}")
def get_order(order: Order = Depends(owned_order)):
    return ok(dump(OrderOut, order))


@router.put("/{order_id}")
def update_order(
    body: OrderUpdate,
    order: Order = Depends(owned_order),
    me: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    if body.status == "shipped" and me.role != "admin":
        raise HTTPException(403, "Only administrators can ship orders")
    if order.status != "pending":
        raise HTTPException(409, "Only pending orders can change")
    claim(db, order, body.status)
    if body.status == "cancelled":
        restock(db, order)
    db.commit()
    return ok(dump(OrderOut, order), "Order updated")


@router.delete("/{order_id}")
def delete_order(order: Order = Depends(owned_order), db: Session = Depends(get_db)):
    if order.status == "shipped":
        raise HTTPException(409, "Shipped orders cannot be deleted")
    if order.status == "pending":
        claim(db, order, "cancelled")
        restock(db, order)
    db.delete(order)
    db.commit()
    return ok(message="Order deleted")
