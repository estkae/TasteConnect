from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class MealType(str, Enum):
    BREAKFAST = "breakfast"
    LUNCH = "lunch"
    DINNER = "dinner"
    SNACK = "snack"
    DESSERT = "dessert"


class DifficultyLevel(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
    EXPERT = "expert"


class FoodPrediction(BaseModel):
    """Single food prediction result"""
    dish_name: str
    confidence: float = Field(ge=0, le=1)
    cuisine_type: Optional[str] = None
    category: Optional[str] = None
    bounding_box: Optional[Dict[str, float]] = None


class NutritionInfo(BaseModel):
    """Nutritional information for a dish"""
    calories: float
    protein_g: float
    carbohydrates_g: float
    fat_g: float
    fiber_g: Optional[float] = None
    sugar_g: Optional[float] = None
    sodium_mg: Optional[float] = None
    cholesterol_mg: Optional[float] = None
    vitamins: Optional[Dict[str, float]] = None
    minerals: Optional[Dict[str, float]] = None


class HealthInfo(BaseModel):
    """Health-related information"""
    gluten_free: bool = False
    dairy_free: bool = False
    vegetarian: bool = False
    vegan: bool = False
    keto_friendly: bool = False
    low_carb: bool = False
    high_protein: bool = False
    heart_healthy: bool = False


class AllergenInfo(BaseModel):
    """Allergen information"""
    name: str
    severity: str = Field(pattern="^(low|medium|high)$")
    present: bool
    trace_amounts: bool = False


class WinePairing(BaseModel):
    """Wine pairing suggestion"""
    wine_name: str
    wine_type: str
    region: str
    pairing_score: float = Field(ge=0, le=1)
    reason: Optional[str] = None
    swiss_wine: bool = False


class RegionalVariation(BaseModel):
    """Regional variation of a dish"""
    canton: str = Field(pattern="^(AG|AI|AR|BE|BL|BS|FR|GE|GL|GR|JU|LU|NE|NW|OW|SG|SH|SO|SZ|TG|TI|UR|VD|VS|ZG|ZH)$")
    variation_name: str
    description: str
    differences: List[str]


class DishAnalysis(BaseModel):
    """Complete analysis of a dish"""
    name: str
    description: Optional[str] = None
    cuisine_type: str
    ingredients: List[str]
    nutrition: Optional[NutritionInfo] = None
    health_info: Optional[HealthInfo] = None
    allergens: List[AllergenInfo] = []
    preparation_time: Optional[int] = None  # in minutes
    difficulty_level: Optional[DifficultyLevel] = None
    regional_variations: List[RegionalVariation] = []
    wine_pairings: List[WinePairing] = []
    swiss_specialty: bool = False
    sustainability_score: Optional[float] = Field(None, ge=0, le=1)
    carbon_footprint: Optional[float] = None  # kg CO2
    local_ingredients_ratio: Optional[float] = Field(None, ge=0, le=1)


class RecognitionRequest(BaseModel):
    """Request for food recognition"""
    image_base64: Optional[str] = None
    image_url: Optional[str] = None
    language: str = Field(default="de", pattern="^(de|fr|it|en)$")
    include_nutrition: bool = True
    include_allergens: bool = True
    user_id: Optional[str] = None


class RecognitionResponse(BaseModel):
    """Response from food recognition"""
    success: bool
    predictions: List[Dict[str, Any]]
    language: str
    model_version: str
    processing_time_ms: Optional[float] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    error_message: Optional[str] = None


class UserPreferences(BaseModel):
    """User dietary preferences and restrictions"""
    user_id: str
    dietary_restrictions: List[str] = []
    allergens: List[str] = []
    preferred_cuisines: List[str] = []
    disliked_ingredients: List[str] = []
    spice_tolerance: int = Field(default=5, ge=1, le=10)
    price_preference: str = Field(default="$$", pattern="^(\$|\$\$|\$\$\$|\$\$\$\$)$")
    sustainability_conscious: bool = False
    prefer_local: bool = False


class PersonalizedRecommendation(BaseModel):
    """Personalized dish recommendation"""
    dish_id: str
    dish_name: str
    restaurant_id: Optional[str] = None
    restaurant_name: Optional[str] = None
    personalization_score: float = Field(ge=0, le=1)
    confidence: float = Field(ge=0, le=1)
    reason: str
    nutrition: Optional[NutritionInfo] = None
    price: Optional[float] = None
    distance_km: Optional[float] = None
    available_now: bool = True
    preparation_time: Optional[int] = None


class ImageMetadata(BaseModel):
    """Metadata for processed images"""
    width: int
    height: int
    format: str
    size_bytes: int
    has_exif: bool
    location: Optional[Dict[str, float]] = None  # lat, lon
    timestamp: Optional[datetime] = None


class BatchRecognitionRequest(BaseModel):
    """Request for batch image processing"""
    images: List[str]  # List of base64 or URLs
    batch_size: int = Field(default=32, le=100)
    parallel_processing: bool = True


class ModelHealthCheck(BaseModel):
    """Model health status"""
    model_loaded: bool
    model_name: str
    device: str
    memory_usage_mb: float
    last_prediction: Optional[datetime] = None
    predictions_count: int = 0
    average_latency_ms: Optional[float] = None
    error_rate: Optional[float] = None


class FeedbackRequest(BaseModel):
    """User feedback on recognition result"""
    prediction_id: str
    user_id: str
    correct: bool
    correct_dish_name: Optional[str] = None
    rating: Optional[int] = Field(None, ge=1, le=5)
    comment: Optional[str] = None


class TrainingMetrics(BaseModel):
    """Model training metrics"""
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    loss: float
    epoch: int
    training_time_seconds: float
    validation_accuracy: Optional[float] = None
    confusion_matrix: Optional[Dict[str, Dict[str, int]]] = None