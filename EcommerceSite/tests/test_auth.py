import pytest
from httpx import AsyncClient
from app.auth import create_access_token


@pytest.mark.asyncio
async def test_register_user(client: AsyncClient):
    """Test user registration."""
    response = await client.post(
        "/auth/register",
        data={
            "email": "newuser@example.com",
            "password": "password123",
            "confirm_password": "password123"
        },
        follow_redirects=False
    )
    assert response.status_code in [200, 303]  # Success or redirect


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient, test_user):
    """Test registration with duplicate email."""
    response = await client.post(
        "/auth/register",
        data={
            "email": test_user.email,
            "password": "password123",
            "confirm_password": "password123"
        }
    )
    assert response.status_code in [200, 400]  # Error shown


@pytest.mark.asyncio
async def test_register_password_mismatch(client: AsyncClient):
    """Test registration with mismatched passwords."""
    response = await client.post(
        "/auth/register",
        data={
            "email": "test@example.com",
            "password": "password123",
            "confirm_password": "different"
        }
    )
    assert response.status_code == 200  # Error shown on page


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient, test_user):
    """Test successful login."""
    response = await client.post(
        "/auth/login",
        data={
            "email": "test@example.com",
            "password": "testpass123"
        },
        follow_redirects=False
    )
    assert response.status_code in [200, 303]
    
    # Check if cookie is set
    if response.status_code == 303:
        assert "access_token" in response.cookies


@pytest.mark.asyncio
async def test_login_invalid_credentials(client: AsyncClient, test_user):
    """Test login with invalid credentials."""
    response = await client.post(
        "/auth/login",
        data={
            "email": "test@example.com",
            "password": "wrongpassword"
        }
    )
    assert response.status_code == 200
    assert b"Invalid" in response.content or b"error" in response.content.lower()


@pytest.mark.asyncio
async def test_login_nonexistent_user(client: AsyncClient):
    """Test login with non-existent user."""
    response = await client.post(
        "/auth/login",
        data={
            "email": "nonexistent@example.com",
            "password": "password123"
        }
    )
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_logout(client: AsyncClient, test_user):
    """Test logout functionality."""
    # First login
    await client.post(
        "/auth/login",
        data={
            "email": "test@example.com",
            "password": "testpass123"
        }
    )
    
    # Then logout
    response = await client.post("/auth/logout", follow_redirects=False)
    assert response.status_code in [200, 303]


@pytest.mark.asyncio
async def test_register_page_loads(client: AsyncClient):
    """Test register page loads."""
    response = await client.get("/auth/register")
    assert response.status_code == 200
    assert b"register" in response.content.lower()


@pytest.mark.asyncio
async def test_login_page_loads(client: AsyncClient):
    """Test login page loads."""
    response = await client.get("/auth/login")
    assert response.status_code == 200
    assert b"login" in response.content.lower()
