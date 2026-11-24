"""
FrugalMart Backend API Server
FastAPI-powered e-commerce mock sandbox engineered for Q1 automation testing.
Simulates a dynamic micro-frontend back-end supporting high-integrity cart operations,
explicit validation, and localized test state management.
"""

from pathlib import Path
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"

app = FastAPI(
    title="FrugalMart E-Commerce Sandbox API",
    description="Controlled fashion marketplace API for UI race conditions & fault injection testing",
    version="1.0.0",
)

# Enable CORS for local testing flexibility
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static assets
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# -----------------------------------------------------------------------------
# Data Models & Schemas
# -----------------------------------------------------------------------------

class Product(BaseModel):
    id: str
    name: str
    category: str
    price: int = Field(..., description="Price in INR (integer rupees)")
    rating: float
    review_count: int
    sizes: List[str]
    image: str
    in_stock: bool = True
    tag: Optional[str] = None


class AddToCartRequest(BaseModel):
    product_id: str
    size: str
    quantity: int = Field(default=1, ge=1, le=10, description="Quantity must be integer between 1 and 10")


class UpdateQuantityRequest(BaseModel):
    quantity: int = Field(..., ge=1, le=10, description="Quantity must be integer between 1 and 10")


class CartItem(BaseModel):
    item_id: str
    product_id: str
    name: str
    size: str
    price: int
    quantity: int
    total: int
    image: str


class CartResponse(BaseModel):
    items: List[CartItem]
    subtotal: int
    shipping: int
    discount: int
    total: int
    item_count: int


# -----------------------------------------------------------------------------
# In-Memory Product Catalog & State Store
# -----------------------------------------------------------------------------

PRODUCTS: Dict[str, Product] = {
    "prod-101": Product(
        id="prod-101",
        name="Classic Oversized Heavyweight Hoodie",
        category="Hoodies",
        price=2499,
        rating=4.8,
        review_count=342,
        sizes=["S", "M", "L", "XL"],
        image="/static/assets/products/prod-101.webp",
        in_stock=True,
        tag="Bestseller",
    ),
    "prod-102": Product(
        id="prod-102",
        name="Relaxed Structured Oxford Cotton Shirt",
        category="Shirts",
        price=1899,
        rating=4.5,
        review_count=189,
        sizes=["S", "M", "L", "XL"],
        image="/static/assets/products/prod-102.webp",
        in_stock=True,
        tag="New",
    ),
    "prod-103": Product(
        id="prod-103",
        name="Tailored Pleated Wide-Leg Chinos",
        category="Trousers",
        price=2199,
        rating=4.7,
        review_count=114,
        sizes=["S", "M", "L", "XL"],
        image="/static/assets/products/prod-103.webp",
        in_stock=True,
    ),
    "prod-104": Product(
        id="prod-104",
        name="Minimalist Monochrome Leather Sneakers",
        category="Footwear",
        price=3499,
        rating=4.9,
        review_count=521,
        sizes=["S", "M", "L", "XL"],
        image="/static/assets/products/prod-104.webp",
        in_stock=True,
        tag="Trending",
    ),
    "prod-105": Product(
        id="prod-105",
        name="Heavyweight Acid-Wash Boxy Tee",
        category="T-Shirts",
        price=1299,
        rating=4.6,
        review_count=230,
        sizes=["S", "M", "L", "XL"],
        image="/static/assets/products/prod-105.webp",
        in_stock=True,
    ),
    "prod-106": Product(
        id="prod-106",
        name="Double-Breasted Wool Blend Overcoat",
        category="Jackets",
        price=5999,
        rating=4.9,
        review_count=98,
        sizes=["S", "M", "L", "XL"],
        image="/static/assets/products/prod-106.webp",
        in_stock=True,
        tag="Premium",
    ),
    "prod-107": Product(
        id="prod-107",
        name="Multi-Pocket Technical Cargo Utility Pants",
        category="Trousers",
        price=2799,
        rating=4.4,
        review_count=165,
        sizes=["S", "M", "L", "XL"],
        image="/static/assets/products/prod-107.webp",
        in_stock=True,
    ),
    "prod-108": Product(
        id="prod-108",
        name="Ribbed Cashmere-Blend Crewneck Sweater",
        category="Knitwear",
        price=2299,
        rating=4.7,
        review_count=204,
        sizes=["S", "M", "L", "XL"],
        image="/static/assets/products/prod-108.webp",
        in_stock=True,
    ),
}

# In-memory cart store: mapping from item_id -> CartItem
CART_STORE: Dict[str, CartItem] = {}


def compute_cart_response() -> CartResponse:
    """Computes server-side derived monetary totals and counts."""
    items = list(CART_STORE.values())
    subtotal = sum(item.total for item in items)
    item_count = sum(item.quantity for item in items)
    # Free shipping on orders >= INR 1500, else INR 99
    shipping = 0 if (subtotal >= 1500 or subtotal == 0) else 99
    discount = 0
    total = subtotal + shipping - discount

    return CartResponse(
        items=items,
        subtotal=subtotal,
        shipping=shipping,
        discount=discount,
        total=total,
        item_count=item_count,
    )


# -----------------------------------------------------------------------------
# Endpoints
# -----------------------------------------------------------------------------

@app.get("/", response_class=FileResponse, summary="Serve FrugalMart UI")
async def get_index():
    index_file = STATIC_DIR / "index.html"
    if not index_file.exists():
        raise HTTPException(status_code=404, detail="Frontend static index.html not found")
    return FileResponse(str(index_file))


@app.get("/api/health", summary="Health check endpoint")
async def health_check():
    return {
        "status": "healthy",
        "service": "FrugalMart Sandbox API",
        "version": "1.0.0",
        "products_available": len(PRODUCTS),
    }


@app.get("/api/products", response_model=List[Product], summary="Fetch product catalog")
async def list_products(category: Optional[str] = None):
    """
    Returns the product catalog.
    Note: Network latency injection (3000ms - 6000ms) will be performed
    externally by Playwright route interception in test scenarios.
    """
    if category:
        return [p for p in PRODUCTS.values() if p.category.lower() == category.lower()]
    return list(PRODUCTS.values())


@app.get("/api/products/{product_id}", response_model=Product, summary="Fetch single product")
async def get_product(product_id: str):
    product = PRODUCTS.get(product_id)
    if not product:
        raise HTTPException(status_code=404, detail=f"Product with ID '{product_id}' not found")
    return product


@app.get("/api/cart", response_model=CartResponse, summary="Retrieve active cart")
async def get_cart():
    return compute_cart_response()


@app.post("/api/cart/items", response_model=CartResponse, status_code=status.HTTP_201_CREATED, summary="Add item to cart")
async def add_item_to_cart(payload: AddToCartRequest):
    product = PRODUCTS.get(payload.product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product '{payload.product_id}' does not exist in catalog",
        )

    if payload.size not in product.sizes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Size '{payload.size}' is not valid for product '{product.name}'. Allowed sizes: {product.sizes}",
        )

    if not isinstance(payload.quantity, int) or payload.quantity < 1 or payload.quantity > 10:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Quantity must be an integer between 1 and 10",
        )

    # Unique compound key per product + size combination
    item_id = f"cart-{payload.product_id}-{payload.size}"

    if item_id in CART_STORE:
        existing = CART_STORE[item_id]
        new_quantity = existing.quantity + payload.quantity
        if new_quantity > 10:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot add {payload.quantity} more. Maximum permitted quantity per item is 10 (current: {existing.quantity})",
            )
        existing.quantity = new_quantity
        existing.total = existing.quantity * existing.price
    else:
        CART_STORE[item_id] = CartItem(
            item_id=item_id,
            product_id=product.id,
            name=product.name,
            size=payload.size,
            price=product.price,
            quantity=payload.quantity,
            total=product.price * payload.quantity,
            image=product.image,
        )

    return compute_cart_response()


@app.put("/api/cart/items/{item_id}/quantity", response_model=CartResponse, summary="Update cart item quantity")
async def update_item_quantity(item_id: str, payload: UpdateQuantityRequest):
    if item_id not in CART_STORE:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cart item '{item_id}' not found in active session",
        )

    if not isinstance(payload.quantity, int) or payload.quantity < 1 or payload.quantity > 10:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Quantity must be an integer between 1 and 10",
        )

    item = CART_STORE[item_id]
    item.quantity = payload.quantity
    item.total = item.quantity * item.price

    return compute_cart_response()


@app.delete("/api/cart/items/{item_id}", response_model=CartResponse, summary="Remove item from cart")
async def remove_item_from_cart(item_id: str):
    if item_id not in CART_STORE:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cart item '{item_id}' not found in active session",
        )

    del CART_STORE[item_id]
    return compute_cart_response()


@app.post("/api/cart/reset", response_model=CartResponse, summary="Reset cart (testing helper)")
async def reset_cart():
    CART_STORE.clear()
    return compute_cart_response()
