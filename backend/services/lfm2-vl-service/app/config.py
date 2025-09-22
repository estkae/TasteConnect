from pydantic_settings import BaseSettings
from typing import Optional, List
from functools import lru_cache


class Settings(BaseSettings):
    """Configuration settings for LFM2-VL service"""

    # API Configuration
    app_name: str = "LFM2-VL Food Recognition Service"
    app_version: str = "0.1.0"
    api_prefix: str = "/api/v1"
    debug: bool = False

    # Server Configuration
    host: str = "0.0.0.0"
    port: int = 8001
    workers: int = 4

    # Model Configuration
    model_name: str = "google/vit-base-patch16-224"
    food_model_path: Optional[str] = "./models/food_recognition_v2.pt"
    confidence_threshold: float = 0.75
    max_predictions: int = 5
    batch_size: int = 32
    device: str = "cuda"  # cuda or cpu

    # TypeDB Configuration
    typedb_server: str = "localhost:1729"
    typedb_database: str = "tasteconnect"
    typedb_username: Optional[str] = "admin"
    typedb_password: Optional[str] = "password"
    typedb_connection_timeout: int = 30

    # Swiss Food Database
    swiss_food_db_enabled: bool = True
    supported_languages: List[str] = ["de", "fr", "it", "en"]
    default_language: str = "de"

    # Image Processing
    max_image_size: int = 10 * 1024 * 1024  # 10MB
    allowed_extensions: List[str] = [".jpg", ".jpeg", ".png", ".webp"]
    image_resize_width: int = 640
    image_resize_height: int = 640

    # Cache Configuration
    redis_url: Optional[str] = "redis://localhost:6379"
    cache_ttl: int = 3600  # 1 hour

    # Security
    api_key: Optional[str] = None
    cors_origins: List[str] = ["*"]

    # Monitoring
    enable_metrics: bool = True
    metrics_port: int = 9090

    # Nutritional Analysis
    enable_nutrition_analysis: bool = True
    nutrition_api_key: Optional[str] = None

    # Swiss-specific Settings
    swiss_cantons: List[str] = [
        "AG", "AI", "AR", "BE", "BL", "BS", "FR", "GE", "GL", "GR",
        "JU", "LU", "NE", "NW", "OW", "SG", "SH", "SO", "SZ", "TG",
        "TI", "UR", "VD", "VS", "ZG", "ZH"
    ]

    class Config:
        env_file = ".env"
        env_prefix = "LFM2VL_"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()