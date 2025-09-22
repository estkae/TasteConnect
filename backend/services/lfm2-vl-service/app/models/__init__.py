"""Model modules for LFM2-VL service"""

from .food_recognition import FoodRecognitionModel
from .schemas import (
    FoodPrediction,
    DishAnalysis,
    NutritionInfo,
    RecognitionResponse,
    HealthInfo,
    UserPreferences,
    PersonalizedRecommendation
)

__all__ = [
    "FoodRecognitionModel",
    "FoodPrediction",
    "DishAnalysis",
    "NutritionInfo",
    "RecognitionResponse",
    "HealthInfo",
    "UserPreferences",
    "PersonalizedRecommendation"
]