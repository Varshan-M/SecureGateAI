from sqlalchemy.orm import Session

from auth import hash_password
from models import Product, User


SYNTHETIC_PRODUCTS = [
    {
        "name": "Apex Wireless Noise-Canceling Headphones",
        "category": "Electronics",
        "description": "Studio-grade acoustic isolation with 40-hour battery life and USB-C fast charging.",
        "price": 199.99,
        "stock": 25,
        "image_url": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=600&auto=format&fit=crop",
    },
    {
        "name": "Chronos Minimalist Smart Watch",
        "category": "Electronics",
        "description": "AMOLED display, heart-rate telemetry, and titanium bezel for everyday wear.",
        "price": 249.00,
        "stock": 18,
        "image_url": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=600&auto=format&fit=crop",
    },
    {
        "name": "Vanguard Mechanical Keyboard",
        "category": "Accessories",
        "description": "Hot-swappable tactile switches, anodized aluminum frame, and per-key backlighting.",
        "price": 149.50,
        "stock": 30,
        "image_url": "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=600&auto=format&fit=crop",
    },
    {
        "name": "AeroRun Performance Sneakers",
        "category": "Footwear",
        "description": "Lightweight breathable mesh upper with responsive foam cushioning.",
        "price": 129.00,
        "stock": 40,
        "image_url": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&auto=format&fit=crop",
    },
    {
        "name": "Nomad Leather Travel Backpack",
        "category": "Bags",
        "description": "16-inch padded laptop compartment with weather-resistant full-grain leather.",
        "price": 175.00,
        "stock": 15,
        "image_url": "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=600&auto=format&fit=crop",
    },
    {
        "name": "Lumina 4K Mirror-less Camera Kit",
        "category": "Electronics",
        "description": "24MP full-frame sensor with 35mm prime lens for crisp low-light photography.",
        "price": 899.00,
        "stock": 8,
        "image_url": "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?w=600&auto=format&fit=crop",
    },
]


def seed_database(db: Session) -> None:
    if db.query(User).count() == 0:
        demo_customer = User(
            email="customer@example.com",
            full_name="Alex Mercer",
            hashed_password=hash_password("CustomerPass123!"),
            role="customer",
        )
        demo_other = User(
            email="bob@example.com",
            full_name="Bob Vance",
            hashed_password=hash_password("BobPass123!"),
            role="customer",
        )
        demo_admin = User(
            email="admin@example.com",
            full_name="Sarah Connor",
            hashed_password=hash_password("AdminPass123!"),
            role="admin",
        )
        db.add_all([demo_customer, demo_other, demo_admin])
        db.commit()

    if db.query(Product).count() == 0:
        for item in SYNTHETIC_PRODUCTS:
            db.add(Product(**item))
        db.commit()
