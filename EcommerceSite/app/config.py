from functools import lru_cache
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with environment variable support for Azure deployment."""
    
    # Environment
    environment: str = "development"  # development, staging, production
    
    # App configuration
    app_name: str = "Modern E-commerce"
    debug: bool = False
    
    # Database configuration
    database_url: Optional[str] = None
    database_url_async: Optional[str] = None
    
    # Security
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # CORS and allowed hosts
    allowed_hosts: list[str] = ["*"]
    cors_origins: list[str] = ["*"]
    
    # Logging
    log_level: str = "INFO"
    
    # Static files and templates
    static_url: str = "/static"
    templates_dir: str = "app/templates"
    
    # Azure-specific settings
    azure_storage_account: Optional[str] = None
    azure_storage_key: Optional[str] = None
    azure_storage_connection_string: Optional[str] = None
    azure_cdn_url: Optional[str] = None
    
    # Azure App Service / Container Apps
    websites_port: Optional[int] = None  # Azure App Service port binding
    port: int = 8000
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.environment == "production"
    
    @property
    def db_url(self) -> str:
        """Get the appropriate database URL based on environment."""
        if self.database_url:
            return self.database_url
        default_db_path = Path(__file__).resolve().parents[1] / "ecommerce.db"
        return f"sqlite:///{default_db_path.as_posix()}"
    
    @property 
    def db_url_async(self) -> str:
        """Get the async database URL."""
        if self.database_url_async:
            return self.database_url_async
        if self.database_url:
            # Convert sync URL to async for common databases
            if self.database_url.startswith("postgresql://"):
                return self.database_url.replace("postgresql://", "postgresql+asyncpg://")
            elif self.database_url.startswith("sqlite:///"):
                return self.database_url.replace("sqlite:///", "sqlite+aiosqlite:///")
        default_db_path = Path(__file__).resolve().parents[1] / "ecommerce.db"
        return f"sqlite+aiosqlite:///{default_db_path.as_posix()}"
    
    @property
    def static_files_url(self) -> str:
        """Get static files URL (CDN or local)."""
        if self.is_production and self.azure_cdn_url:
            return self.azure_cdn_url
        return self.static_url


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()