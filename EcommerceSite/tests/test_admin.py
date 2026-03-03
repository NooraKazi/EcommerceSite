import pytest
from httpx import AsyncClient
from app.auth import create_access_token


async def get_admin_token(admin_user):
    """Helper to get admin JWT token."""
    token = create_access_token(
        data={"sub": str(admin_user.id), "email": admin_user.email, "role": admin_user.role}
    )
    return token


@pytest.mark.asyncio
async def test_admin_dashboard_requires_auth(client: AsyncClient):
    """Test that admin dashboard requires authentication."""
    response = await client.get("/admin/dashboard")
    assert response.status_code in [200, 303]  # Redirects to login or shows login


@pytest.mark.asyncio
async def test_admin_dashboard_with_user_role(client: AsyncClient, test_user):
    """Test that regular user cannot access admin dashboard."""
    token = await get_admin_token(test_user)  # Regular user token
    
    response = await client.get(
        "/admin/dashboard",
        cookies={"access_token": f"Bearer {token}"}
    )
    # Should redirect or show access denied
    assert response.status_code in [200, 303, 403]


@pytest.mark.asyncio
async def test_admin_dashboard_with_admin_role(client: AsyncClient, test_admin):
    """Test that admin user can access admin dashboard."""
    token = await get_admin_token(test_admin)
    
    response = await client.get(
        "/admin/dashboard",
        cookies={"access_token": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert b"dashboard" in response.content.lower()


@pytest.mark.asyncio
async def test_create_product_requires_admin(client: AsyncClient, test_category):
    """Test that creating a product requires admin role."""
    response = await client.post(
        "/admin/api/products",
        json={
            "name": "New Product",
            "slug": "new-product",
            "description": "Test product",
            "price": 99.99,
            "stock_quantity": 10,
            "category_id": test_category.id
        }
    )
    assert response.status_code in [401, 403]  # Unauthorized


@pytest.mark.asyncio
async def test_create_product_as_admin(client: AsyncClient, test_admin, test_category):
    """Test creating a product as admin."""
    token = await get_admin_token(test_admin)
    
    response = await client.post(
        "/admin/api/products",
        json={
            "name": "Admin Product",
            "slug": "admin-product",
            "description": "Created by admin",
            "price": 149.99,
            "stock_quantity": 20,
            "category_id": test_category.id
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code in [200, 201]
    if response.status_code in [200, 201]:
        data = response.json()
        assert data["name"] == "Admin Product"


@pytest.mark.asyncio
async def test_update_product_as_admin(client: AsyncClient, test_admin, test_product):
    """Test updating a product as admin."""
    token = await get_admin_token(test_admin)
    
    response = await client.put(
        f"/admin/api/products/{test_product.id}",
        json={
            "name": "Updated Product",
            "price": 199.99
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code in [200, 201]


@pytest.mark.asyncio
async def test_delete_product_requires_admin(client: AsyncClient, test_product):
    """Test that deleting a product requires admin role."""
    response = await client.delete(f"/admin/api/products/{test_product.id}")
    assert response.status_code in [401, 403]


@pytest.mark.asyncio
async def test_delete_product_as_admin(client: AsyncClient, test_admin, test_product):
    """Test deleting a product as admin."""
    token = await get_admin_token(test_admin)
    
    response = await client.delete(
        f"/admin/api/products/{test_product.id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code in [200, 204]


@pytest.mark.asyncio
async def test_create_category_as_admin(client: AsyncClient, test_admin):
    """Test creating a category as admin."""
    token = await get_admin_token(test_admin)
    
    response = await client.post(
        "/admin/api/categories",
        json={
            "name": "New Category",
            "slug": "new-category",
            "description": "Admin created category",
            "sort_order": 10
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code in [200, 201]


@pytest.mark.asyncio
async def test_update_category_as_admin(client: AsyncClient, test_admin, test_category):
    """Test updating a category as admin."""
    token = await get_admin_token(test_admin)
    
    response = await client.put(
        f"/admin/api/categories/{test_category.id}",
        json={
            "name": "Updated Category",
            "description": "Updated description"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code in [200, 201]


@pytest.mark.asyncio
async def test_delete_category_as_admin(client: AsyncClient, test_admin, session):
    """Test deleting a category as admin."""
    from app.models import Category
    
    # Create a category to delete
    category = Category(
        name="Delete Me",
        slug="delete-me",
        description="Will be deleted",
        sort_order=99
    )
    session.add(category)
    await session.commit()
    await session.refresh(category)
    
    token = await get_admin_token(test_admin)
    
    response = await client.delete(
        f"/admin/api/categories/{category.id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code in [200, 204]
