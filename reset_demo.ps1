# Resets demo-ecommerce/backend/routes/product_routes.py to its controlled SQL Injection state for live demos.
$target = Join-Path $PSScriptRoot "demo-ecommerce\backend\routes\product_routes.py"

$content = @'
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
        # Controlled Vulnerability A: SQL Injection via string concatenation
        conn = get_raw_sqlite_connection()
        try:
            query = "SELECT id, name, category, description, price, stock, image_url FROM products WHERE category = '" + category + "'"
            rows = conn.execute(query).fetchall()
            return [dict(row) for row in rows]
        finally:
            conn.close()
    return db.query(Product).all()


@router.get("/search", response_model=List[ProductOut])
def search_products(q: str = Query(..., min_length=1)):
    # Controlled Vulnerability A: SQL Injection in product search
    conn = get_raw_sqlite_connection()
    try:
        if "'" in q:
            query = "SELECT id, name, category, description, price, stock, image_url FROM products WHERE category = '" + q + "'"
        else:
            query = "SELECT id, name, category, description, price, stock, image_url FROM products WHERE name LIKE '%" + q + "%' OR description LIKE '%" + q + "%'"
        rows = conn.execute(query).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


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
'@

[System.IO.File]::WriteAllText($target, $content, (New-Object System.Text.UTF8Encoding $false))
Write-Host "Reset complete: demo-ecommerce is back in its vulnerable SQL Injection demo state." -ForegroundColor Green
