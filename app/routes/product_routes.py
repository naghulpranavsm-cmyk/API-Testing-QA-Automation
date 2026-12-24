"""Product catalogue: public reads, admin writes."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth import admin_user
from app.database import get_db
from app.models import Product
from app.routes.common import ItemId, Limit, Skip, dump, get_or_404, ok, page
from app.schemas import ProductIn, ProductOut

router = APIRouter(prefix="/api/products", tags=["Products"])
ADMIN = [Depends(admin_user)]


@router.get("")
def list_products(skip: Skip = 0, limit: Limit = 20, db: Session = Depends(get_db)):
    return page(db, Product, ProductOut, skip, limit)


@router.get("/{product_id}")
def get_product(product_id: ItemId, db: Session = Depends(get_db)):
    return ok(dump(ProductOut, get_or_404(db, Product, product_id)))


@router.post("", status_code=201, dependencies=ADMIN)
def create_product(body: ProductIn, db: Session = Depends(get_db)):
    product = Product(**body.model_dump())
    db.add(product)
    db.commit()
    return ok(dump(ProductOut, product), "Product created")


@router.put("/{product_id}", dependencies=ADMIN)
def update_product(product_id: ItemId, body: ProductIn, db: Session = Depends(get_db)):
    product = get_or_404(db, Product, product_id)
    for field, value in body.model_dump().items():
        setattr(product, field, value)
    db.commit()
    return ok(dump(ProductOut, product), "Product updated")


@router.delete("/{product_id}", dependencies=ADMIN)
def delete_product(product_id: ItemId, db: Session = Depends(get_db)):
    db.delete(get_or_404(db, Product, product_id))
    db.commit()  # Products used by orders are protected -> 409
    return ok(message="Product deleted")
