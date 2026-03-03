import asyncio
import sys
import os

# Add the app directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import get_session_factory
from app.models import Category, Product, User
from app.services.auth_service import AuthService
from app.schemas import UserCreate


class TestUserCreate:
    """Simple class to mimic UserCreate for seeding."""
    def __init__(self, name, email, password):
        self.name = name
        self.email = email
        self.password = password


async def seed_database():
    """Seed the database with sample data."""
    
    session_factory = get_session_factory()
    async with session_factory() as session:
        try:
            # Create categories
            categories_data = [
                {
                    "name": "Electronics",
                    "slug": "electronics",
                    "description": "Latest gadgets and electronic devices",
                    "hero_image": "/static/images/categories/electronics.jpg",
                    "sort_order": 1
                },
                {
                    "name": "Clothing",
                    "slug": "clothing", 
                    "description": "Fashion and apparel for all occasions",
                    "hero_image": "/static/images/categories/clothing.jpg",
                    "sort_order": 2
                },
                {
                    "name": "Home & Garden",
                    "slug": "home-garden",
                    "description": "Everything for your home and outdoor spaces",
                    "hero_image": "/static/images/categories/home-garden.jpg",
                    "sort_order": 3
                },
                {
                    "name": "Sports & Outdoors",
                    "slug": "sports-outdoors",
                    "description": "Gear for active lifestyles and outdoor adventures",
                    "hero_image": "/static/images/categories/sports.jpg",
                    "sort_order": 4
                }
            ]
            
            categories = {}
            for cat_data in categories_data:
                category = Category(**cat_data)
                session.add(category)
                await session.flush()
                categories[cat_data["slug"]] = category
                print(f"Created category: {category.name}")
            
            # Create products - more than 5 per category to test limit
            products_data = [
                # Electronics (6 products, 2 discounted)
                {
                    "name": "Wireless Bluetooth Headphones",
                    "slug": "wireless-bluetooth-headphones",
                    "description": "High-quality wireless headphones with noise cancellation and 30-hour battery life.",
                    "primary_image_url": "/static/images/products/headphones.jpg",
                    "price": 199.99,
                    "discount_percent": 20.0,
                    "stock_quantity": 50,
                    "is_discounted": True,
                    "category_id": categories["electronics"].id
                },
                {
                    "name": "Smart Watch Pro",
                    "slug": "smart-watch-pro",
                    "description": "Advanced smartwatch with health monitoring, GPS, and 7-day battery.",
                    "primary_image_url": "/static/images/products/smartwatch.jpg",
                    "price": 299.99,
                    "stock_quantity": 30,
                    "category_id": categories["electronics"].id
                },
                {
                    "name": "4K Webcam",
                    "slug": "4k-webcam",
                    "description": "Ultra HD webcam perfect for video calls and streaming.",
                    "primary_image_url": "/static/images/products/webcam.jpg",
                    "price": 129.99,
                    "discount_percent": 15.0,
                    "stock_quantity": 25,
                    "is_discounted": True,
                    "category_id": categories["electronics"].id
                },
                {
                    "name": "Wireless Charging Pad",
                    "slug": "wireless-charging-pad",
                    "description": "Fast wireless charging pad compatible with all Qi-enabled devices.",
                    "primary_image_url": "/static/images/products/charger.jpg",
                    "price": 49.99,
                    "stock_quantity": 100,
                    "category_id": categories["electronics"].id
                },
                {
                    "name": "Portable Bluetooth Speaker",
                    "slug": "portable-bluetooth-speaker",
                    "description": "Compact speaker with impressive sound quality and waterproof design.",
                    "primary_image_url": "/static/images/products/speaker.jpg",
                    "price": 79.99,
                    "stock_quantity": 40,
                    "category_id": categories["electronics"].id
                },
                {
                    "name": "USB-C Hub",
                    "slug": "usb-c-hub",
                    "description": "Multi-port USB-C hub with HDMI, USB 3.0, and power delivery.",
                    "primary_image_url": "/static/images/products/usb-hub.jpg",
                    "price": 69.99,
                    "stock_quantity": 60,
                    "category_id": categories["electronics"].id
                },
                
                # Clothing (6 products, 3 discounted)
                {
                    "name": "Classic Cotton T-Shirt",
                    "slug": "classic-cotton-t-shirt",
                    "description": "Comfortable 100% cotton t-shirt in various colors and sizes.",
                    "primary_image_url": "/static/images/products/tshirt.jpg",
                    "price": 24.99,
                    "discount_percent": 30.0,
                    "stock_quantity": 200,
                    "is_discounted": True,
                    "category_id": categories["clothing"].id
                },
                {
                    "name": "Denim Jeans",
                    "slug": "denim-jeans",
                    "description": "Premium denim jeans with a perfect fit and lasting quality.",
                    "primary_image_url": "/static/images/products/jeans.jpg",
                    "price": 89.99,
                    "stock_quantity": 80,
                    "category_id": categories["clothing"].id
                },
                {
                    "name": "Winter Jacket",
                    "slug": "winter-jacket",
                    "description": "Warm and stylish winter jacket with water-resistant coating.",
                    "primary_image_url": "/static/images/products/jacket.jpg",
                    "price": 149.99,
                    "discount_percent": 25.0,
                    "stock_quantity": 45,
                    "is_discounted": True,
                    "category_id": categories["clothing"].id
                },
                {
                    "name": "Running Shoes",
                    "slug": "running-shoes",
                    "description": "Lightweight running shoes with excellent cushioning and support.",
                    "primary_image_url": "/static/images/products/shoes.jpg",
                    "price": 119.99,
                    "discount_percent": 10.0,
                    "stock_quantity": 60,
                    "is_discounted": True,
                    "category_id": categories["clothing"].id
                },
                {
                    "name": "Wool Sweater",
                    "slug": "wool-sweater",
                    "description": "Cozy wool sweater perfect for cold weather, available in multiple colors.",
                    "primary_image_url": "/static/images/products/sweater.jpg",
                    "price": 79.99,
                    "stock_quantity": 35,
                    "category_id": categories["clothing"].id
                },
                {
                    "name": "Baseball Cap",
                    "slug": "baseball-cap",
                    "description": "Classic baseball cap with adjustable strap and embroidered logo.",
                    "primary_image_url": "/static/images/products/cap.jpg",
                    "price": 29.99,
                    "stock_quantity": 150,
                    "category_id": categories["clothing"].id
                },
                
                # Home & Garden (5 products, 1 discounted)
                {
                    "name": "Indoor Plant Set",
                    "slug": "indoor-plant-set",
                    "description": "Collection of low-maintenance indoor plants to brighten your space.",
                    "primary_image_url": "/static/images/products/plants.jpg",
                    "price": 59.99,
                    "discount_percent": 20.0,
                    "stock_quantity": 40,
                    "is_discounted": True,
                    "category_id": categories["home-garden"].id
                },
                {
                    "name": "Kitchen Knife Set",
                    "slug": "kitchen-knife-set",
                    "description": "Professional-grade knife set with wooden block and sharpening steel.",
                    "primary_image_url": "/static/images/products/knives.jpg",
                    "price": 199.99,
                    "stock_quantity": 25,
                    "category_id": categories["home-garden"].id
                },
                {
                    "name": "Decorative Throw Pillows",
                    "slug": "decorative-throw-pillows",
                    "description": "Set of colorful throw pillows to accent your living room or bedroom.",
                    "primary_image_url": "/static/images/products/pillows.jpg",
                    "price": 49.99,
                    "stock_quantity": 75,
                    "category_id": categories["home-garden"].id
                },
                {
                    "name": "Garden Tool Set",
                    "slug": "garden-tool-set",
                    "description": "Essential gardening tools including trowel, pruners, and gloves.",
                    "primary_image_url": "/static/images/products/garden-tools.jpg",
                    "price": 89.99,
                    "stock_quantity": 30,
                    "category_id": categories["home-garden"].id
                },
                {
                    "name": "Table Lamp",
                    "slug": "table-lamp",
                    "description": "Modern table lamp with adjustable brightness and USB charging port.",
                    "primary_image_url": "/static/images/products/lamp.jpg",
                    "price": 79.99,
                    "stock_quantity": 50,
                    "category_id": categories["home-garden"].id
                },
                
                # Sports & Outdoors (5 products, 2 discounted)
                {
                    "name": "Yoga Mat",
                    "slug": "yoga-mat",
                    "description": "Non-slip yoga mat with excellent grip and cushioning for all poses.",
                    "primary_image_url": "/static/images/products/yoga-mat.jpg",
                    "price": 39.99,
                    "discount_percent": 15.0,
                    "stock_quantity": 80,
                    "is_discounted": True,
                    "category_id": categories["sports-outdoors"].id
                },
                {
                    "name": "Water Bottle",
                    "slug": "water-bottle",
                    "description": "Insulated stainless steel water bottle that keeps drinks cold for 24 hours.",
                    "primary_image_url": "/static/images/products/water-bottle.jpg",
                    "price": 34.99,
                    "stock_quantity": 120,
                    "category_id": categories["sports-outdoors"].id
                },
                {
                    "name": "Hiking Backpack",
                    "slug": "hiking-backpack",
                    "description": "Durable hiking backpack with multiple compartments and rain cover.",
                    "primary_image_url": "/static/images/products/backpack.jpg",
                    "price": 129.99,
                    "discount_percent": 25.0,
                    "stock_quantity": 35,
                    "is_discounted": True,
                    "category_id": categories["sports-outdoors"].id
                },
                {
                    "name": "Resistance Bands Set",
                    "slug": "resistance-bands-set",
                    "description": "Complete set of resistance bands for strength training and rehabilitation.",
                    "primary_image_url": "/static/images/products/bands.jpg",
                    "price": 29.99,
                    "stock_quantity": 90,
                    "category_id": categories["sports-outdoors"].id
                },
                {
                    "name": "Camping Chair",
                    "slug": "camping-chair",
                    "description": "Lightweight folding chair perfect for camping, picnics, and outdoor events.",
                    "primary_image_url": "/static/images/products/chair.jpg",
                    "price": 59.99,
                    "stock_quantity": 55,
                    "category_id": categories["sports-outdoors"].id
                }
            ]
            
            for prod_data in products_data:
                # Calculate discounted price if needed
                if prod_data.get("discount_percent"):
                    original_price = prod_data["price"]
                    discount = prod_data["discount_percent"]
                    prod_data["discounted_price"] = original_price * (1 - discount / 100)
                
                product = Product(**prod_data)
                session.add(product)
                print(f"Created product: {product.name}")
            
            await session.flush()
            
            # Create admin user
            auth_service = AuthService(session)
            admin_user = await auth_service.create_user(
                TestUserCreate(
                    name='Admin User',
                    email='admin@modernshop.com',
                    password='admin123'
                )
            )
            admin_user.role = "admin"
            session.add(admin_user)
            print(f"Created admin user: {admin_user.email}")
            
            # Create regular test user
            test_user = await auth_service.create_user(
                TestUserCreate(
                    name='Test User',  
                    email='test@example.com',
                    password='test123'
                )
            )
            print(f"Created test user: {test_user.email}")
            
            await session.commit()
            print("\n✅ Database seeded successfully!")
            print("Admin login: admin@modernshop.com / admin123")
            print("Test login: test@example.com / test123")
            
        except Exception as e:
            await session.rollback()
            print(f"❌ Error seeding database: {e}")
            raise


if __name__ == "__main__":
    print("🌱 Seeding database...")
    asyncio.run(seed_database())