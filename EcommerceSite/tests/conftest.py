import pytest
import asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import get_db, Base
from app.models import User, Category, Product
from app.auth import get_password_hash


# Use in-memory SQLite for testing
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
async def engine():
    """Create a new database engine for each test."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    await engine.dispose()


@pytest.fixture(scope="function")
async def session(engine):
    """Create a new database session for each test."""
    async_session = async_sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    async with async_session() as session:
        yield session


@pytest.fixture(scope="function")
async def client(session):
    """Create a test client with database override."""
    async def override_get_db():
        yield session
    
    app.dependency_overrides[get_db] = override_get_db
    
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    
    app.dependency_overrides.clear()


@pytest.fixture
async def test_user(session: AsyncSession):
    """Create a test user."""
    user = User(
        email="test@example.com",
        hashed_password=get_password_hash("testpass123"),
        role="user"
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


@pytest.fixture
async def test_admin(session: AsyncSession):
    """Create a test admin user."""
    admin = User(
        email="admin@example.com",
        hashed_password=get_password_hash("adminpass123"),
        role="admin"
    )
    session.add(admin)
    await session.commit()
    await session.refresh(admin)
    return admin


@pytest.fixture
async def test_category(session: AsyncSession):
    """Create a test category."""
    category = Category(
        name="Test Category",
        slug="test-category",
        description="A test category",
        sort_order=1
    )
    session.add(category)
    await session.commit()
    await session.refresh(category)
    return category


@pytest.fixture
async def test_product(session: AsyncSession, test_category):
    """Create a test product."""
    product = Product(
        name="Test Product",
        slug="test-product",
        description="A test product",
        price=99.99,
        stock_quantity=10,
        category_id=test_category.id,
        primary_image_url="https://example.com/image.jpg",
        is_discounted=False
    )
    session.add(product)
    await session.commit()
    await session.refresh(product)
    return product


@pytest.fixture
async def test_discounted_product(session: AsyncSession, test_category):
    """Create a test discounted product."""
    product = Product(
        name="Discounted Product",
        slug="discounted-product",
        description="A discounted product",
        price=100.00,
        discounted_price=75.00,
        discount_percent=25.0,
        stock_quantity=5,
        category_id=test_category.id,
        primary_image_url="https://example.com/discounted.jpg",
        is_discounted=True
    )
    session.add(product)
    await session.commit()
    await session.refresh(product)
    return product


@pytest.fixture
async def test_categories_with_products(session: AsyncSession):
    """Create multiple categories with products for testing."""
    categories = []
    
    for i in range(3):
        category = Category(
            name=f"Category {i+1}",
            slug=f"category-{i+1}",
            description=f"Test category {i+1}",
            sort_order=i+1
        )
        session.add(category)
        await session.flush()
        
        # Add products to each category
        for j in range(6):  # More than 5 to test pagination
            product = Product(
                name=f"Product {j+1} in Category {i+1}",
                slug=f"product-{i+1}-{j+1}",
                description=f"Test product {j+1}",
                price=50.00 + (j * 10),
                stock_quantity=10,
                category_id=category.id,
                is_discounted=(j % 2 == 0),  # Every other product is discounted
                discounted_price=(50.00 + (j * 10)) * 0.8 if j % 2 == 0 else None,
                discount_percent=20.0 if j % 2 == 0 else None
            )
            session.add(product)
        
        categories.append(category)
    
    await session.commit()
    return categories
