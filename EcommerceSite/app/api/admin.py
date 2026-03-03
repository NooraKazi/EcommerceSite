from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from pathlib import Path
from typing import List
from app.database import get_db
from app.schemas import Category, CategoryCreate, CategoryUpdate, Product, ProductCreate, ProductUpdate, UserResponse
from app.services.category_service import CategoryService
from app.services.product_service import ProductService
from app.auth import optional_user_from_cookie, require_admin_role
from app.api.auth import get_current_admin_user

router = APIRouter()
TEMPLATES_DIR = Path(__file__).resolve().parents[1] / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@router.get("/login")
async def admin_login_page(request: Request):
    """Admin login page."""
    user = optional_user_from_cookie(request)
    if user.get('user_id') and user.get('role') == 'admin':  # Admin already logged in
        return RedirectResponse(url="/admin/dashboard", status_code=302)
    
    return templates.TemplateResponse("auth/login.html", {  # Reuse login template or create admin-specific
        "request": request,
        "page_title": "Admin Login",
        "is_admin_login": True,
        "user": {}
    })


@router.get("/dashboard")
async def admin_dashboard(
    request: Request,
    current_admin: UserResponse = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """Admin dashboard."""
    category_service = CategoryService(db)
    product_service = ProductService(db)
    
    # Get summary data
    categories = await category_service.get_all_categories()
    products = await product_service.get_all_products()
    
    # Calculate stats
    total_products = len(products)
    total_categories = len(categories)
    low_stock_products = [p for p in products if p.stock_quantity <= 10 and p.stock_quantity > 0]
    out_of_stock_products = [p for p in products if p.stock_quantity == 0]
    
    stats = {
        "total_products": total_products,
        "total_categories": total_categories,
        "low_stock_count": len(low_stock_products),
        "out_of_stock_count": len(out_of_stock_products)
    }
    
    return templates.TemplateResponse("admin/dashboard.html", {
        "request": request,
        "current_user": current_admin,
        "categories": categories,
        "products": products,
        "stats": stats,
        "page_title": "Admin Dashboard"
    })

@router.get("/api/products/low-stock")
async def get_low_stock_products(
    current_admin: UserResponse = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """Get products with low stock (<=10 items)."""
    product_service = ProductService(db)
    products = await product_service.get_all_products()
    return [p for p in products if p.stock_quantity <= 10 and p.stock_quantity > 0]


# Category management endpoints
@router.get("/categories", response_model=List[Category])
async def get_categories(
    current_admin: UserResponse = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all categories for admin."""
    category_service = CategoryService(db)
    return await category_service.get_all_categories()


@router.post("/categories", response_model=Category)
async def create_category(
    category_data: CategoryCreate,
    current_admin: UserResponse = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new category."""
    category_service = CategoryService(db)
    return await category_service.create_category(category_data)


@router.put("/categories/{category_id}", response_model=Category)
async def update_category(
    category_id: int,
    category_data: CategoryUpdate,
    current_admin: UserResponse = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a category."""
    category_service = CategoryService(db)
    category = await category_service.update_category(category_id, category_data)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category


@router.delete("/categories/{category_id}")
async def delete_category(
    category_id: int,
    current_admin: UserResponse = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a category."""
    category_service = CategoryService(db)
    success = await category_service.delete_category(category_id)
    if not success:
        raise HTTPException(status_code=404, detail="Category not found")
    return {"message": "Category deleted successfully"}


# Product management endpoints
@router.get("/products", response_model=List[Product])
async def get_products(
    current_admin: UserResponse = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all products for admin."""
    product_service = ProductService(db)
    return await product_service.get_all_products()


@router.post("/products", response_model=Product)
async def create_product(
    product_data: ProductCreate,
    current_admin: UserResponse = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new product."""
    product_service = ProductService(db)
    return await product_service.create_product(product_data)


@router.put("/products/{product_id}", response_model=Product)
async def update_product(
    product_id: int,
    product_data: ProductUpdate,
    current_admin: UserResponse = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a product."""
    product_service = ProductService(db)
    product = await product_service.update_product(product_id, product_data)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.delete("/products/{product_id}")
async def delete_product(
    product_id: int,
    current_admin: UserResponse = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a product."""
    product_service = ProductService(db)
    success = await product_service.delete_product(product_id)
    if not success:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product deleted successfully"}