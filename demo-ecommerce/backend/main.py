import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Ensure local imports work when invoked from repo root or backend dir
BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from config import CORS_ALLOW_ORIGINS, DEBUG_MODE
from database import Base, SessionLocal, engine
from routes import admin_routes, auth_routes, cart_routes, order_routes, product_routes
from seed import seed_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="NovaMart Demo E-Commerce API",
    description="Local synthetic e-commerce application for SecureGate AI vulnerability lab.",
    version="1.0.0",
    debug=DEBUG_MODE,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ALLOW_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_routes.router, prefix="/api")
app.include_router(product_routes.router, prefix="/api")
app.include_router(cart_routes.router, prefix="/api")
app.include_router(order_routes.router, prefix="/api")
app.include_router(admin_routes.router, prefix="/api")


@app.get("/api/health")
def health_check():
    return {"status": "ok", "service": "demo-ecommerce"}
