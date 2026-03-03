from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from typing import List, Optional, Dict
from app.models import Category, Product
from app.schemas import CategoryCreate, CategoryUpdate, CategoryWithProducts


class CategoryService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_all_categories(self) -> List[Category]:
        """Get all categories ordered by sort_order."""
        result = await self.db.execute(
            select(Category).order_by(Category.sort_order, Category.name)
        )
        return result.scalars().all()
    
    async def get_category_by_id(self, category_id: int) -> Optional[Category]:
        """Get category by ID."""
        result = await self.db.execute(
            select(Category).where(Category.id == category_id)
        )
        return result.scalar_one_or_none()
    
    async def get_category_by_slug(self, slug: str) -> Optional[Category]:
        """Get category by slug."""
        result = await self.db.execute(
            select(Category).where(Category.slug == slug)
        )
        return result.scalar_one_or_none()
    
    async def get_category_by_slug_with_products(self, slug: str, limit: int = 5) -> Optional[CategoryWithProducts]:
        """Get category by slug with up to N products."""
        # Get category
        category = await self.get_category_by_slug(slug)
        if not category:
            return None
        
        # Get products for this category (limited)
        products_result = await self.db.execute(
            select(Product)
            .options(selectinload(Product.category))
            .where(Product.category_id == category.id)
            .order_by(Product.name)
            .limit(limit)
        )
        products = products_result.scalars().all()
        
        # Convert to CategoryWithProducts
        return CategoryWithProducts(
            **category.__dict__,
            products=products
        )
    
    async def get_categories_with_products(self, limit_per_category: int = 5) -> List[CategoryWithProducts]:
        """Get all categories with up to N products each."""
        categories = await self.get_all_categories()
        result = []
        
        for category in categories:
            # Get products for this category (limited)
            products_result = await self.db.execute(
                select(Product)
                .options(selectinload(Product.category))
                .where(Product.category_id == category.id)
                .order_by(Product.name)
                .limit(limit_per_category)
            )
            products = products_result.scalars().all()
            
            # Create CategoryWithProducts
            category_with_products = CategoryWithProducts(
                **category.__dict__,
                products=products
            )
            result.append(category_with_products)
        
        return result
    
    async def create_category(self, category_data: CategoryCreate) -> Category:
        """Create a new category."""
        category = Category(**category_data.model_dump())
        self.db.add(category)
        await self.db.flush()
        await self.db.refresh(category)
        return category
    
    async def update_category(self, category_id: int, category_data: CategoryUpdate) -> Optional[Category]:
        """Update a category."""
        category = await self.get_category_by_id(category_id)
        if not category:
            return None
        
        # Update fields
        update_data = category_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(category, field, value)
        
        await self.db.flush()
        await self.db.refresh(category)
        return category
    
    async def delete_category(self, category_id: int) -> bool:
        """Delete a category."""
        category = await self.get_category_by_id(category_id)
        if not category:
            return False
        
        await self.db.delete(category)
        return True