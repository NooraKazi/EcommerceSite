import asyncio
from app.database import get_db
from app.services.product_service import ProductService

async def test_service():
    """Test if the service layer works"""
    try:
        async for session in get_db():
            ps = ProductService(session)
            result = await ps.get_discounted_products_by_category()
            print(f"✓ Service works! Found {len(result)} categories with discounted products")
            for cat, prods in result.items():
                print(f"  - {cat}: {len(prods)} products")
            break
    except Exception as e:
        print(f"✗ Service error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_service())
