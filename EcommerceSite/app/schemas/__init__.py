from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime


# Category schemas
class CategoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    slug: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    hero_image: Optional[str] = None
    sort_order: int = 0


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(CategoryBase):
    name: Optional[str] = None
    slug: Optional[str] = None


class Category(CategoryBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# Product schemas
class ProductBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    slug: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    primary_image_url: Optional[str] = None
    gallery: Optional[str] = None
    price: float = Field(..., gt=0)
    discount_percent: Optional[float] = Field(None, ge=0, le=100)
    discounted_price: Optional[float] = Field(None, gt=0)
    stock_quantity: int = Field(default=0, ge=0)
    is_discounted: bool = False
    category_id: int


class ProductCreate(ProductBase):
    pass


class ProductUpdate(ProductBase):
    name: Optional[str] = None
    slug: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)
    category_id: Optional[int] = None


class Product(ProductBase):
    id: int
    created_at: datetime
    final_price: float
    category: Category
    
    class Config:
        from_attributes = True


class ProductSummary(BaseModel):
    """Simplified product schema for listings."""
    id: int
    name: str
    slug: str
    primary_image_url: Optional[str]
    price: float
    discount_percent: Optional[float] = None
    discounted_price: Optional[float]
    final_price: float
    stock_quantity: int = 0
    is_discounted: bool
    
    class Config:
        from_attributes = True


# User schemas
class UserBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserUpdate(UserBase):
    name: Optional[str] = None
    email: Optional[EmailStr] = None


class User(UserBase):
    id: int
    role: str
    created_at: datetime
    is_admin: bool
    
    class Config:
        from_attributes = True


# Authentication schemas
class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class UserRegister(UserCreate):
    confirm_password: str = Field(..., min_length=8)

    def passwords_match(self) -> bool:
        return self.password == self.confirm_password


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    email: Optional[str] = None
    user_id: Optional[int] = None


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str
    is_admin: bool
    created_at: datetime
    
    class Config:
        from_attributes = True
    created_at: datetime
    
    class Config:
        from_attributes = True


# Auth schemas
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    email: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


# Category with products (for homepage/products page)
class CategoryWithProducts(Category):
    products: List[ProductSummary] = []