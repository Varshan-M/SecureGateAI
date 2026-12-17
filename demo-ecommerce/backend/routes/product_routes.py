from sqlalchemy import or_
import html
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from database import get_db, get_raw_sqlite_connection
from models import Product
from schemas import ProductOut

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("", response_model=List[ProductOut])
def list_products(category: Optional[str] = None, db: Session = Depends(get_db)):
    if category:
        products = db.query(Product).filter(Product.category == category).all()
        return products
    return db.query(Product).all()


@router.get("/search", response_model=List[ProductOut])
def search_products(q: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    search_term = f"%{q}%"
    products = db.query(Product).filter(
        or_(
            Product.name.ilike(search_term),
            Product.description.ilike(search_term)
        )
    ).all()
    return products


@router.get("/banner", response_class=HTMLResponse)
def render_search_banner(term: str = "Featured"):
    safe_term = html.escape(term)
    html_content = f"<div class='promo-banner'>Showing results for: <strong>{safe_term}</strong></div>"
    return HTMLResponse(content=html_content)


@router.get("/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product