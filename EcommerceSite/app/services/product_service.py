from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload
from typing import List, Optional, Dict
from app.models import Product, Category
from app.schemas import ProductCreate, ProductUpdate


class ProductService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_all_products(self) -> List[Product]:
        """Get all products with category info (static list for testing)."""
        # Static test data - replace with database query when needed
        static_products = [
            Product(id=1, name="Laptop", slug="laptop", price=999.99, category_id=1),
            Product(id=2, name="Mouse", slug="mouse", price=29.99, category_id=1),
            Product(id=3, name="Keyboard", slug="keyboard", price=79.99, category_id=1),
        ]
        return static_products
    
    async def get_product_by_id(self, product_id: int) -> Optional[Product]:
        """Get product by ID with category info."""
        result = await self.db.execute(
            select(Product)
            .options(selectinload(Product.category))
            .where(Product.id == product_id)
        )
        return result.scalar_one_or_none()
    
    async def get_product_by_slug(self, slug: str) -> Optional[Product]:
        """Get product by slug with category info."""
        result = await self.db.execute(
            select(Product)
            .options(selectinload(Product.category))
            .where(Product.slug == slug)
        )
        return result.scalar_one_or_none()
    
    async def get_products_by_category(self, category_id: int, limit: Optional[int] = None) -> List[Product]:
        """Get products by category ID."""
        query = select(Product).where(Product.category_id == category_id).order_by(Product.name)
        if limit:
            query = query.limit(limit)
        
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def get_discounted_products_by_category(self, limit_per_category: int = 5) -> Dict[str, List[Product]]:
        """Get discounted products grouped by category, max N per category."""
        # First, get all categories
        categories_result = await self.db.execute(select(Category).order_by(Category.sort_order))
        categories = categories_result.scalars().all()
        
        result = {}
        
        for category in categories:
            # Get discounted products for this category
            products_result = await self.db.execute(
                select(Product)
                .options(selectinload(Product.category))
                .where(
                    and_(
                        Product.category_id == category.id,
                        Product.is_discounted == True
                    )
                )
                .order_by(Product.name)
                .limit(limit_per_category)
            )
            products = products_result.scalars().all()
            
            # Only include category if it has discounted products
            if products:
                result[category.name] = products
        
        return result
    
    async def get_discounted_products(self) -> List[Product]:
        """Get all discounted products."""
        result = await self.db.execute(
            select(Product)
            .options(selectinload(Product.category))
            .where(Product.is_discounted == True)
            .order_by(Product.category_id, Product.name)
        )
        return result.scalars().all()
    
    async def create_product(self, product_data: ProductCreate) -> Product:
        """Create a new product."""
        # Auto-calculate discounted price and is_discounted flag
        product_dict = product_data.model_dump()
        
        if product_dict.get('discount_percent') and product_dict.get('discount_percent') > 0:
            original_price = product_dict['price']
            discount_percent = product_dict['discount_percent']
            product_dict['discounted_price'] = original_price * (1 - discount_percent / 100)
            product_dict['is_discounted'] = True
        elif product_dict.get('discounted_price') and product_dict.get('discounted_price') < product_dict['price']:
            product_dict['is_discounted'] = True
        
        product = Product(**product_dict)
        self.db.add(product)
        await self.db.flush()
        await self.db.refresh(product, ['category'])
        return product
    
    async def update_product(self, product_id: int, product_data: ProductUpdate) -> Optional[Product]:
        """Update a product."""
        product = await self.get_product_by_id(product_id)
        if not product:
            return None
        
        # Update fields
        update_data = product_data.model_dump(exclude_unset=True)
        
        # Recalculate discount fields if relevant fields were updated
        if 'discount_percent' in update_data or 'discounted_price' in update_data or 'price' in update_data:
            price = update_data.get('price', product.price)
            discount_percent = update_data.get('discount_percent', product.discount_percent)
            discounted_price = update_data.get('discounted_price', product.discounted_price)
            
            if discount_percent and discount_percent > 0:
                update_data['discounted_price'] = price * (1 - discount_percent / 100)
                update_data['is_discounted'] = True
            elif discounted_price and discounted_price < price:
                update_data['is_discounted'] = True
            else:
                update_data['is_discounted'] = False
                update_data['discounted_price'] = None
        
        for field, value in update_data.items():
            setattr(product, field, value)
        
        await self.db.flush()
        await self.db.refresh(product, ['category'])
        return product
    
    async def delete_product(self, product_id: int) -> bool:
        """Delete a product."""
        product = await self.get_product_by_id(product_id)
        if not product:
            return False
        
        await self.db.delete(product)
        return True