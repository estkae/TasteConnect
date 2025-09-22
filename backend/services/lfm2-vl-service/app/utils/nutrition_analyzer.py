import json
from typing import Dict, List, Optional, Any
from loguru import logger
import httpx
import asyncio

from app.models.schemas import NutritionInfo, HealthInfo


class NutritionAnalyzer:
    """
    Analyze nutritional content of dishes
    Specialized for Swiss and international cuisine
    """

    def __init__(self, settings):
        self.settings = settings
        self.nutrition_database = self._load_nutrition_database()
        self.swiss_food_database = self._load_swiss_food_database()

    def _load_nutrition_database(self) -> Dict[str, Any]:
        """Load nutritional database for common ingredients"""
        # In production, load from database or API
        return {
            # Swiss ingredients
            "gruyere_cheese": {
                "calories_per_100g": 413,
                "protein": 29.8,
                "fat": 32.3,
                "carbs": 0.4,
                "calcium": 1011,
                "sodium": 336
            },
            "emmental_cheese": {
                "calories_per_100g": 379,
                "protein": 28.4,
                "fat": 29.7,
                "carbs": 0.4,
                "calcium": 1080,
                "sodium": 450
            },
            "raclette_cheese": {
                "calories_per_100g": 357,
                "protein": 25,
                "fat": 28,
                "carbs": 0.1,
                "calcium": 750,
                "sodium": 800
            },
            "rosti_potatoes": {
                "calories_per_100g": 130,
                "protein": 2.5,
                "fat": 4.5,
                "carbs": 20,
                "fiber": 2.2,
                "potassium": 425
            },
            "bundnerfleisch": {
                "calories_per_100g": 255,
                "protein": 38,
                "fat": 11,
                "carbs": 0,
                "iron": 3.5,
                "sodium": 1800
            },
            # Common ingredients
            "chicken_breast": {
                "calories_per_100g": 165,
                "protein": 31,
                "fat": 3.6,
                "carbs": 0,
                "iron": 1
            },
            "salmon": {
                "calories_per_100g": 208,
                "protein": 20,
                "fat": 13,
                "carbs": 0,
                "omega3": 2.3
            },
            "rice": {
                "calories_per_100g": 130,
                "protein": 2.7,
                "fat": 0.3,
                "carbs": 28,
                "fiber": 0.4
            },
            "pasta": {
                "calories_per_100g": 131,
                "protein": 5,
                "fat": 1.1,
                "carbs": 25,
                "fiber": 1.8
            }
        }

    def _load_swiss_food_database(self) -> Dict[str, Any]:
        """Load Swiss-specific food database"""
        return {
            "Fondue": {
                "typical_serving_g": 200,
                "ingredients": ["gruyere_cheese", "emmental_cheese", "white_wine", "garlic"],
                "calories": 680,
                "protein": 42,
                "fat": 52,
                "carbs": 4,
                "calcium": 1600,
                "allergens": ["dairy", "sulphites"],
                "dietary_info": {
                    "vegetarian": True,
                    "gluten_free": True,
                    "high_calcium": True
                }
            },
            "Raclette": {
                "typical_serving_g": 180,
                "ingredients": ["raclette_cheese", "potatoes", "pickles"],
                "calories": 580,
                "protein": 28,
                "fat": 42,
                "carbs": 25,
                "calcium": 900,
                "allergens": ["dairy"],
                "dietary_info": {
                    "vegetarian": True,
                    "gluten_free": True
                }
            },
            "Rösti": {
                "typical_serving_g": 250,
                "ingredients": ["potatoes", "butter", "salt"],
                "calories": 320,
                "protein": 6,
                "fat": 11,
                "carbs": 50,
                "fiber": 5.5,
                "allergens": ["dairy"],
                "dietary_info": {
                    "vegetarian": True,
                    "vegan": False,
                    "gluten_free": True
                }
            },
            "Zürcher Geschnetzeltes": {
                "typical_serving_g": 300,
                "ingredients": ["veal", "cream", "white_wine", "mushrooms"],
                "calories": 480,
                "protein": 35,
                "fat": 28,
                "carbs": 12,
                "iron": 3,
                "allergens": ["dairy", "sulphites"],
                "dietary_info": {
                    "vegetarian": False,
                    "gluten_free": True,
                    "high_protein": True
                }
            },
            "Birchermüesli": {
                "typical_serving_g": 200,
                "ingredients": ["oats", "apple", "yogurt", "nuts", "honey"],
                "calories": 280,
                "protein": 9,
                "fat": 8,
                "carbs": 45,
                "fiber": 6,
                "allergens": ["dairy", "nuts", "gluten"],
                "dietary_info": {
                    "vegetarian": True,
                    "high_fiber": True,
                    "heart_healthy": True
                }
            },
            "Älplermagronen": {
                "typical_serving_g": 350,
                "ingredients": ["pasta", "potatoes", "cheese", "cream", "onions"],
                "calories": 620,
                "protein": 22,
                "fat": 28,
                "carbs": 68,
                "calcium": 450,
                "allergens": ["dairy", "gluten"],
                "dietary_info": {
                    "vegetarian": True,
                    "comfort_food": True
                }
            }
        }

    async def analyze(
        self,
        dish_name: str,
        ingredients: List[str],
        serving_size_g: Optional[float] = None
    ) -> NutritionInfo:
        """
        Analyze nutritional content of a dish

        Args:
            dish_name: Name of the dish
            ingredients: List of ingredients
            serving_size_g: Serving size in grams

        Returns:
            NutritionInfo object with nutritional data
        """
        try:
            # Check if dish is in Swiss database
            if dish_name in self.swiss_food_database:
                return self._get_swiss_dish_nutrition(dish_name)

            # Otherwise, calculate from ingredients
            return await self._calculate_nutrition_from_ingredients(
                ingredients, serving_size_g
            )

        except Exception as e:
            logger.error(f"Nutrition analysis failed: {e}")
            # Return default values
            return NutritionInfo(
                calories=0,
                protein_g=0,
                carbohydrates_g=0,
                fat_g=0
            )

    def _get_swiss_dish_nutrition(self, dish_name: str) -> NutritionInfo:
        """Get nutrition for Swiss dishes"""
        dish_data = self.swiss_food_database[dish_name]

        return NutritionInfo(
            calories=dish_data["calories"],
            protein_g=dish_data["protein"],
            carbohydrates_g=dish_data["carbs"],
            fat_g=dish_data["fat"],
            fiber_g=dish_data.get("fiber"),
            sodium_mg=dish_data.get("sodium"),
            cholesterol_mg=dish_data.get("cholesterol"),
            vitamins={
                "calcium_mg": dish_data.get("calcium"),
                "iron_mg": dish_data.get("iron")
            } if dish_data.get("calcium") or dish_data.get("iron") else None
        )

    async def _calculate_nutrition_from_ingredients(
        self,
        ingredients: List[str],
        serving_size_g: Optional[float] = None
    ) -> NutritionInfo:
        """Calculate nutrition from ingredient list"""

        total_nutrition = {
            "calories": 0,
            "protein": 0,
            "fat": 0,
            "carbs": 0,
            "fiber": 0,
            "sodium": 0
        }

        # Default serving size
        if not serving_size_g:
            serving_size_g = 300  # Default 300g serving

        # Estimate ingredient proportions
        ingredient_weight = serving_size_g / max(len(ingredients), 1)

        for ingredient in ingredients:
            # Normalize ingredient name
            ingredient_key = ingredient.lower().replace(" ", "_")

            if ingredient_key in self.nutrition_database:
                nutrient_data = self.nutrition_database[ingredient_key]

                # Calculate nutrition for portion
                portion_factor = ingredient_weight / 100  # Data is per 100g

                total_nutrition["calories"] += nutrient_data.get("calories_per_100g", 0) * portion_factor
                total_nutrition["protein"] += nutrient_data.get("protein", 0) * portion_factor
                total_nutrition["fat"] += nutrient_data.get("fat", 0) * portion_factor
                total_nutrition["carbs"] += nutrient_data.get("carbs", 0) * portion_factor
                total_nutrition["fiber"] += nutrient_data.get("fiber", 0) * portion_factor
                total_nutrition["sodium"] += nutrient_data.get("sodium", 0) * portion_factor

        return NutritionInfo(
            calories=round(total_nutrition["calories"]),
            protein_g=round(total_nutrition["protein"], 1),
            carbohydrates_g=round(total_nutrition["carbs"], 1),
            fat_g=round(total_nutrition["fat"], 1),
            fiber_g=round(total_nutrition["fiber"], 1) if total_nutrition["fiber"] > 0 else None,
            sodium_mg=round(total_nutrition["sodium"]) if total_nutrition["sodium"] > 0 else None
        )

    def get_health_info(self, dish_name: str) -> HealthInfo:
        """Get health-related information for a dish"""

        health_info = HealthInfo()

        # Check Swiss database
        if dish_name in self.swiss_food_database:
            dish_data = self.swiss_food_database[dish_name]
            dietary_info = dish_data.get("dietary_info", {})

            health_info.vegetarian = dietary_info.get("vegetarian", False)
            health_info.vegan = dietary_info.get("vegan", False)
            health_info.gluten_free = dietary_info.get("gluten_free", False)
            health_info.dairy_free = not any(
                "dairy" in allergen.lower()
                for allergen in dish_data.get("allergens", [])
            )

            # Calculate based on nutrition
            if dish_data.get("carbs", 0) < 20:
                health_info.low_carb = True
            if dish_data.get("carbs", 0) < 10:
                health_info.keto_friendly = True
            if dish_data.get("protein", 0) > 25:
                health_info.high_protein = True
            if dietary_info.get("heart_healthy"):
                health_info.heart_healthy = True

        return health_info

    def get_allergens(self, dish_name: str) -> List[str]:
        """Get allergen information for a dish"""

        if dish_name in self.swiss_food_database:
            return self.swiss_food_database[dish_name].get("allergens", [])

        # Default common allergens based on dish name patterns
        allergens = []

        dish_lower = dish_name.lower()

        # Check for common allergen patterns
        if "cheese" in dish_lower or "käse" in dish_lower or "fromage" in dish_lower:
            allergens.append("dairy")
        if "bread" in dish_lower or "brot" in dish_lower or "pain" in dish_lower:
            allergens.append("gluten")
        if "nut" in dish_lower or "nuss" in dish_lower or "noix" in dish_lower:
            allergens.append("nuts")
        if "fish" in dish_lower or "fisch" in dish_lower or "poisson" in dish_lower:
            allergens.append("fish")
        if "shrimp" in dish_lower or "prawn" in dish_lower:
            allergens.append("shellfish")

        return allergens

    def calculate_meal_balance(self, nutrition: NutritionInfo) -> Dict[str, Any]:
        """Calculate meal balance and recommendations"""

        total_calories = nutrition.calories
        protein_calories = nutrition.protein_g * 4
        carb_calories = nutrition.carbohydrates_g * 4
        fat_calories = nutrition.fat_g * 9

        # Calculate macronutrient percentages
        protein_percent = (protein_calories / total_calories * 100) if total_calories > 0 else 0
        carb_percent = (carb_calories / total_calories * 100) if total_calories > 0 else 0
        fat_percent = (fat_calories / total_calories * 100) if total_calories > 0 else 0

        # Determine balance rating
        balance_score = 0
        recommendations = []

        # Ideal ranges: Protein 15-30%, Carbs 45-65%, Fat 20-35%
        if 15 <= protein_percent <= 30:
            balance_score += 33
        elif protein_percent < 15:
            recommendations.append("Consider adding more protein")
        else:
            recommendations.append("High protein content")

        if 45 <= carb_percent <= 65:
            balance_score += 33
        elif carb_percent < 45:
            recommendations.append("Low carbohydrate content")
        else:
            recommendations.append("High carbohydrate content")

        if 20 <= fat_percent <= 35:
            balance_score += 34
        elif fat_percent < 20:
            recommendations.append("Low fat content")
        else:
            recommendations.append("High fat content - consider portion size")

        return {
            "balance_score": balance_score,
            "protein_percent": round(protein_percent, 1),
            "carb_percent": round(carb_percent, 1),
            "fat_percent": round(fat_percent, 1),
            "recommendations": recommendations,
            "is_balanced": balance_score >= 66
        }

    def estimate_carbon_footprint(self, dish_name: str, ingredients: List[str]) -> float:
        """Estimate carbon footprint of a dish (kg CO2)"""

        # Simplified carbon footprint estimation
        carbon_factors = {
            "beef": 27.0,
            "lamb": 39.2,
            "cheese": 13.5,
            "pork": 12.1,
            "chicken": 6.9,
            "fish": 5.4,
            "eggs": 4.8,
            "milk": 2.8,
            "rice": 2.7,
            "vegetables": 2.0,
            "fruits": 1.1,
            "potatoes": 0.9
        }

        total_carbon = 0
        ingredient_count = len(ingredients) if ingredients else 1

        for ingredient in ingredients:
            ingredient_lower = ingredient.lower()

            # Find matching carbon factor
            for food_type, carbon_value in carbon_factors.items():
                if food_type in ingredient_lower:
                    # Assume equal portions
                    total_carbon += carbon_value / ingredient_count
                    break
            else:
                # Default for unknown ingredients
                total_carbon += 2.0 / ingredient_count

        return round(total_carbon, 2)