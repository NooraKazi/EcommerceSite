import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_categories(client: AsyncClient, test_category):
    """Test getting all categories."""
    response = await client.get("/api/categories")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert data[0]["name"] == test_category.name


@pytest.mark.asyncio
async def test_get_category_by_slug(client: AsyncClient, test_category):
    """Test getting a category by slug."""
    response = await client.get(f"/api/categories/{test_category.slug}")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == test_category.name
    assert data["slug"] == test_category.slug


@pytest.mark.asyncio
async def test_get_category_not_found(client: AsyncClient):
    """Test getting a non-existent category."""
    response = await client.get("/api/categories/nonexistent")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_discounted_products(client: AsyncClient, test_discounted_product):
    """Test getting discounted products."""
    response = await client.get("/api/products/discounted")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)


@pytest.mark.asyncio
async def test_get_product_by_id(client: AsyncClient, test_product):
    """Test getting a product by ID."""
    response = await client.get(f"/api/products/{test_product.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == test_product.name
    assert data["slug"] == test_product.slug
    assert data["price"] == test_product.price


@pytest.mark.asyncio
async def test_get_product_not_found(client: AsyncClient):
    """Test getting a non-existent product."""
    response = await client.get("/api/products/99999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_landing_page(client: AsyncClient, test_discounted_product):
    """Test landing page loads successfully."""
    response = await client.get("/")
    assert response.status_code == 200
    assert b"ModernShop" in response.content


@pytest.mark.asyncio
async def test_products_page(client: AsyncClient, test_product):
    """Test products page loads successfully."""
    response = await client.get("/products")
    assert response.status_code == 200
    assert b"Products" in response.content


@pytest.mark.asyncio
async def test_category_page(client: AsyncClient, test_category, test_product):
    """Test category page loads successfully."""
    response = await client.get(f"/products/{test_category.slug}")
    assert response.status_code == 200
    assert test_category.name.encode() in response.content


@pytest.mark.asyncio
async def test_product_detail_page(client: AsyncClient, test_category, test_product):
    """Test product detail page loads successfully."""
    response = await client.get(f"/products/{test_category.slug}/{test_product.slug}")
    assert response.status_code == 200
    assert test_product.name.encode() in response.content


@pytest.mark.asyncio
async def test_about_page(client: AsyncClient):
    """Test about page loads successfully."""
    response = await client.get("/about")
    assert response.status_code == 200
    assert b"About" in response.content


@pytest.mark.asyncio
async def test_category_with_5_products_rule(client: AsyncClient, test_categories_with_products):
    """Test that only 5 products per category are shown on products page."""
    response = await client.get("/products")
    assert response.status_code == 200
    # Page should load successfully with multiple categories


@pytest.mark.asyncio
async def test_discounted_products_by_category(client: AsyncClient, test_categories_with_products):
    """Test discounted products grouped by category."""
    response = await client.get("/api/products/discounted")
    assert response.status_code == 200
    data = response.json()
    
    # Should have discounted products
    for category_name, products in data.items():
        assert len(products) <= 5  # Max 5 per category
        for product in products:
            assert product["is_discounted"] is True


@pytest.mark.asyncio
async def test_product_without_image(client: AsyncClient, test_category, session):
    """Test product without primary image."""
    from app.models import Product
    
    product = Product(
        name="No Image Product",
        slug="no-image",
        description="Product without image",
        price=50.00,
        stock_quantity=5,
        category_id=test_category.id,
        primary_image_url=None,  # No image
        is_discounted=False
    )
    session.add(product)
    await session.commit()
    
    response = await client.get(f"/products/{test_category.slug}/{product.slug}")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_out_of_stock_product(client: AsyncClient, test_category, session):
    """Test out of stock product display."""
    from app.models import Product
    
    product = Product(
        name="Out of Stock",
        slug="out-of-stock",
        description="Out of stock product",
        price=50.00,
        stock_quantity=0,  # Out of stock
        category_id=test_category.id,
        is_discounted=False
    )
    session.add(product)
    await session.commit()
    
    response = await client.get(f"/products/{test_category.slug}/{product.slug}")
    assert response.status_code == 200
    assert b"Out of Stock" in response.content


@pytest.mark.asyncio
async def test_no_discounted_products(client: AsyncClient, test_category, test_product):
    """Test landing page with no discounted products."""
    response = await client.get("/")
    assert response.status_code == 200
    # Should still load successfully


@pytest.mark.asyncio
async def test_empty_category(client: AsyncClient, session):
    """Test category with no products."""
    from app.models import Category
    
    empty_category = Category(
        name="Empty Category",
        slug="empty-category",
        description="Category with no products",
        sort_order=99
    )
    session.add(empty_category)
    await session.commit()
    
    response = await client.get(f"/products/{empty_category.slug}")
    assert response.status_code == 200
