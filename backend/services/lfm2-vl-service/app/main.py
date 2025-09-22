from fastapi import FastAPI, HTTPException, File, UploadFile, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from typing import List, Optional, Dict, Any
import uvicorn
from loguru import logger

from app.config import get_settings
from app.models.food_recognition import FoodRecognitionModel
from app.models.schemas import (
    FoodPrediction,
    DishAnalysis,
    NutritionInfo,
    RecognitionResponse,
    HealthInfo
)
from app.utils.image_processor import ImageProcessor
from app.utils.typedb_client import TypeDBClient
from app.utils.nutrition_analyzer import NutritionAnalyzer

settings = get_settings()

# Global model instances
food_model: Optional[FoodRecognitionModel] = None
typedb_client: Optional[TypeDBClient] = None
image_processor: Optional[ImageProcessor] = None
nutrition_analyzer: Optional[NutritionAnalyzer] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle"""
    global food_model, typedb_client, image_processor, nutrition_analyzer

    logger.info("Initializing LFM2-VL Service...")

    # Initialize models and services
    try:
        food_model = FoodRecognitionModel(settings)
        await food_model.initialize()

        typedb_client = TypeDBClient(settings)
        await typedb_client.connect()

        image_processor = ImageProcessor(settings)
        nutrition_analyzer = NutritionAnalyzer(settings)

        logger.success("LFM2-VL Service initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize service: {e}")
        raise

    yield

    # Cleanup
    logger.info("Shutting down LFM2-VL Service...")
    if typedb_client:
        await typedb_client.disconnect()
    logger.info("Service shutdown complete")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
    docs_url=f"{settings.api_prefix}/docs",
    redoc_url=f"{settings.api_prefix}/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "LFM2-VL Food Recognition",
        "version": settings.app_version,
        "status": "operational"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": food_model is not None,
        "typedb_connected": typedb_client and typedb_client.is_connected(),
        "device": settings.device
    }


@app.post(f"{settings.api_prefix}/recognize", response_model=RecognitionResponse)
async def recognize_food(
    file: UploadFile = File(...),
    language: str = "de",
    include_nutrition: bool = True,
    include_allergens: bool = True,
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """
    Recognize food from uploaded image

    - **file**: Image file (JPEG, PNG, WebP)
    - **language**: Response language (de, fr, it, en)
    - **include_nutrition**: Include nutritional information
    - **include_allergens**: Include allergen information
    """

    # Validate file extension
    if not any(file.filename.lower().endswith(ext) for ext in settings.allowed_extensions):
        raise HTTPException(400, f"Invalid file type. Allowed: {settings.allowed_extensions}")

    # Validate file size
    contents = await file.read()
    if len(contents) > settings.max_image_size:
        raise HTTPException(400, f"File too large. Max size: {settings.max_image_size} bytes")

    try:
        # Process image
        processed_image = await image_processor.process_image(contents)

        # Run food recognition
        predictions = await food_model.predict(processed_image)

        # Filter by confidence threshold
        filtered_predictions = [
            p for p in predictions
            if p.confidence >= settings.confidence_threshold
        ][:settings.max_predictions]

        # Enrich with TypeDB knowledge
        enriched_predictions = []
        for pred in filtered_predictions:
            dish_info = await typedb_client.get_dish_info(pred.dish_name, language)

            # Analyze nutrition if requested
            nutrition_info = None
            if include_nutrition:
                nutrition_info = await nutrition_analyzer.analyze(
                    dish_name=pred.dish_name,
                    ingredients=dish_info.get("ingredients", [])
                )

            # Get allergen information
            allergens = []
            if include_allergens:
                allergens = await typedb_client.get_allergens(pred.dish_name)

            enriched_predictions.append({
                **pred.dict(),
                "description": dish_info.get("description"),
                "cuisine": dish_info.get("cuisine_type"),
                "ingredients": dish_info.get("ingredients"),
                "nutrition": nutrition_info,
                "allergens": allergens,
                "swiss_specialty": dish_info.get("swiss_origin", False)
            })

        # Store recognition in background for learning
        background_tasks.add_task(
            store_recognition_result,
            image_hash=hash(contents),
            predictions=enriched_predictions
        )

        return RecognitionResponse(
            success=True,
            predictions=enriched_predictions,
            language=language,
            model_version=settings.app_version
        )

    except Exception as e:
        logger.error(f"Recognition failed: {e}")
        raise HTTPException(500, f"Recognition failed: {str(e)}")


@app.post(f"{settings.api_prefix}/analyze-dish")
async def analyze_dish(
    dish_name: str,
    canton: Optional[str] = None,
    language: str = "de"
) -> DishAnalysis:
    """
    Analyze a specific dish by name

    - **dish_name**: Name of the dish
    - **canton**: Swiss canton for regional variations
    - **language**: Response language
    """

    try:
        # Get dish information from TypeDB
        dish_info = await typedb_client.get_dish_info(dish_name, language)

        if not dish_info:
            raise HTTPException(404, f"Dish '{dish_name}' not found")

        # Get nutritional analysis
        nutrition = await nutrition_analyzer.analyze(
            dish_name=dish_name,
            ingredients=dish_info.get("ingredients", [])
        )

        # Get regional variations if canton specified
        variations = []
        if canton and canton in settings.swiss_cantons:
            variations = await typedb_client.get_regional_variations(
                dish_name, canton
            )

        # Get wine pairings
        wine_pairings = await typedb_client.get_wine_pairings(dish_name)

        return DishAnalysis(
            name=dish_name,
            description=dish_info.get("description"),
            cuisine_type=dish_info.get("cuisine_type"),
            ingredients=dish_info.get("ingredients", []),
            nutrition=nutrition,
            allergens=dish_info.get("allergens", []),
            preparation_time=dish_info.get("preparation_time"),
            difficulty_level=dish_info.get("difficulty_level"),
            regional_variations=variations,
            wine_pairings=wine_pairings,
            swiss_specialty=dish_info.get("swiss_origin", False),
            sustainability_score=dish_info.get("sustainability_score")
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Dish analysis failed: {e}")
        raise HTTPException(500, f"Analysis failed: {str(e)}")


@app.post(f"{settings.api_prefix}/compare-dishes")
async def compare_dishes(
    dish_names: List[str],
    comparison_aspects: List[str] = ["nutrition", "allergens", "sustainability"]
) -> Dict[str, Any]:
    """
    Compare multiple dishes

    - **dish_names**: List of dish names to compare
    - **comparison_aspects**: Aspects to compare
    """

    if len(dish_names) < 2:
        raise HTTPException(400, "At least 2 dishes required for comparison")

    if len(dish_names) > 5:
        raise HTTPException(400, "Maximum 5 dishes for comparison")

    try:
        comparisons = {}

        for dish in dish_names:
            dish_data = {}

            if "nutrition" in comparison_aspects:
                nutrition = await nutrition_analyzer.analyze(dish, [])
                dish_data["nutrition"] = nutrition

            if "allergens" in comparison_aspects:
                allergens = await typedb_client.get_allergens(dish)
                dish_data["allergens"] = allergens

            if "sustainability" in comparison_aspects:
                sustainability = await typedb_client.get_sustainability_score(dish)
                dish_data["sustainability"] = sustainability

            comparisons[dish] = dish_data

        return {
            "comparison": comparisons,
            "recommendation": await generate_comparison_recommendation(comparisons)
        }

    except Exception as e:
        logger.error(f"Comparison failed: {e}")
        raise HTTPException(500, f"Comparison failed: {str(e)}")


@app.post(f"{settings.api_prefix}/personalized-recommendation")
async def get_personalized_recommendation(
    user_id: str,
    meal_type: str = "lunch",
    canton: Optional[str] = None,
    max_results: int = 5
) -> List[Dict[str, Any]]:
    """
    Get personalized food recommendations for a user

    - **user_id**: User identifier
    - **meal_type**: Type of meal (breakfast, lunch, dinner)
    - **canton**: Swiss canton for regional preferences
    - **max_results**: Maximum number of recommendations
    """

    try:
        # Get user preferences from TypeDB
        user_preferences = await typedb_client.get_user_preferences(user_id)

        # Get dietary restrictions
        dietary_restrictions = user_preferences.get("dietary_restrictions", [])
        allergens = user_preferences.get("allergens", [])

        # Generate recommendations
        recommendations = await food_model.generate_recommendations(
            preferences=user_preferences,
            meal_type=meal_type,
            canton=canton,
            exclude_allergens=allergens,
            dietary_restrictions=dietary_restrictions
        )

        # Score and rank recommendations
        scored_recommendations = []
        for rec in recommendations:
            score = await typedb_client.calculate_recommendation_score(
                user_id, rec["dish_id"]
            )
            scored_recommendations.append({
                **rec,
                "personalization_score": score,
                "reason": generate_recommendation_reason(
                    rec, user_preferences, score
                )
            })

        # Sort by score and return top results
        scored_recommendations.sort(
            key=lambda x: x["personalization_score"],
            reverse=True
        )

        return scored_recommendations[:max_results]

    except Exception as e:
        logger.error(f"Recommendation generation failed: {e}")
        raise HTTPException(500, f"Failed to generate recommendations: {str(e)}")


async def store_recognition_result(image_hash: int, predictions: List[Dict]):
    """Store recognition results for continuous learning"""
    try:
        await typedb_client.store_recognition(image_hash, predictions)
    except Exception as e:
        logger.error(f"Failed to store recognition result: {e}")


async def generate_comparison_recommendation(comparisons: Dict) -> str:
    """Generate recommendation based on dish comparison"""
    # Simple logic for demonstration
    best_nutrition = min(comparisons.items(),
                        key=lambda x: x[1].get("nutrition", {}).get("calories", float('inf')))
    return f"Based on nutritional value, we recommend: {best_nutrition[0]}"


def generate_recommendation_reason(rec: Dict, preferences: Dict, score: float) -> str:
    """Generate human-readable reason for recommendation"""
    reasons = []

    if score > 0.8:
        reasons.append("Highly matches your taste profile")
    elif score > 0.6:
        reasons.append("Good match for your preferences")

    if rec.get("swiss_specialty"):
        reasons.append("Authentic Swiss specialty")

    if rec.get("sustainability_score", 0) > 0.7:
        reasons.append("Sustainably sourced ingredients")

    return " | ".join(reasons) if reasons else "Recommended based on popularity"


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        workers=1 if settings.debug else settings.workers
    )