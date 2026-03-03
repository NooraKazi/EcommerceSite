from fastapi import APIRouter, Depends, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from pathlib import Path
from app.database import get_db
from app.services.product_service import ProductService
from app.services.category_service import CategoryService
from app.auth import optional_user_from_cookie

router = APIRouter()
TEMPLATES_DIR = Path(__file__).resolve().parents[1] / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@router.get("/")
async def landing_page(request: Request, db: AsyncSession = Depends(get_db)):
    """Landing page with discounted products."""
    product_service = ProductService(db)
    discounted_products = await product_service.get_discounted_products_by_category(limit_per_category=5)
    user = optional_user_from_cookie(request)
    
    return templates.TemplateResponse("index.html", {
        "request": request,
        "discounted_products": discounted_products,
        "page_title": "Home",
        "user": user
    })


@router.get("/products")
async def products_page(request: Request, db: AsyncSession = Depends(get_db)):
    """Products page organized by categories."""
    category_service = CategoryService(db)
    categories_with_products = await category_service.get_categories_with_products(limit_per_category=5)
    user = optional_user_from_cookie(request)
    
    return templates.TemplateResponse("products.html", {
        "request": request,
        "categories": categories_with_products,
        "page_title": "Products",
        "user": user
    })


@router.get("/products/{category_slug}")
async def category_page(category_slug: str, request: Request, db: AsyncSession = Depends(get_db)):
    """Category page showing products in that category."""
    category_service = CategoryService(db)
    category = await category_service.get_category_by_slug_with_products(category_slug, limit=5)
    user = optional_user_from_cookie(request)
    
    if not category:
        return templates.TemplateResponse("404.html", {
            "request": request,
            "page_title": "Category Not Found",
            "user": user
        }, status_code=404)
    
    return templates.TemplateResponse("category.html", {
        "request": request,
        "category": category,
        "page_title": category.name,
        "user": user
    })


@router.get("/products/{category_slug}/{product_slug}")
async def product_detail_page(category_slug: str, product_slug: str, request: Request, db: AsyncSession = Depends(get_db)):
    """Product detail page."""
    product_service = ProductService(db)
    category_service = CategoryService(db)
    user = optional_user_from_cookie(request)
    
    # Get the product
    product = await product_service.get_product_by_slug(product_slug)
    
    if not product or product.category.slug != category_slug:
        return templates.TemplateResponse("404.html", {
            "request": request,
            "page_title": "Product Not Found",
            "user": user
        }, status_code=404)
    
    # Get related products from the same category
    category = await category_service.get_category_by_slug_with_products(category_slug, limit=10)
    related_products = [p for p in category.products if p.id != product.id][:4] if category else []
    
    return templates.TemplateResponse("product_detail.html", {
        "request": request,
        "product": product,
        "related_products": related_products,
        "page_title": product.name,
        "user": user
    })


@router.get("/about")
async def about_page(request: Request):
    """About page."""
    user = optional_user_from_cookie(request)
    return templates.TemplateResponse("about.html", {
        "request": request,
        "page_title": "About Us",
        "user": user
    })


# API endpoints for data access
@router.get("/api/categories")
async def get_categories(db: AsyncSession = Depends(get_db)):
    """Get all categories."""
    category_service = CategoryService(db)
    return await category_service.get_all_categories()


@router.get("/api/categories/{slug}")
async def get_category(slug: str, db: AsyncSession = Depends(get_db)):
    """Get category by slug with products."""
    category_service = CategoryService(db)
    return await category_service.get_category_by_slug_with_products(slug)


@router.get("/api/products/{product_id}")
async def get_product(product_id: int, db: AsyncSession = Depends(get_db)):
    """Get product by ID."""
    product_service = ProductService(db)
    return await product_service.get_product_by_id(product_id)


@router.get("/api/products/discounted")
async def get_discounted_products(db: AsyncSession = Depends(get_db)):
    """Get discounted products grouped by category."""
    product_service = ProductService(db)
    return await product_service.get_discounted_products_by_category(limit_per_category=5)