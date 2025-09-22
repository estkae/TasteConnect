import torch
import torch.nn as nn
from torch.nn import functional as F
from torchvision import transforms
from transformers import ViTForImageClassification, ViTImageProcessor, AutoModelForImageClassification
import timm
from PIL import Image
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from loguru import logger
import asyncio
from concurrent.futures import ThreadPoolExecutor
import json
import os

from app.models.schemas import FoodPrediction


class FoodRecognitionModel:
    """
    LFM2-VL: Large Food Model v2 - Vision & Language
    Advanced food recognition using Vision Transformers and multi-modal learning
    """

    def __init__(self, settings):
        self.settings = settings
        self.device = torch.device(
            settings.device if torch.cuda.is_available() else "cpu"
        )
        self.model = None
        self.processor = None
        self.transform = None
        self.food_categories = None
        self.swiss_dishes = None
        self.executor = ThreadPoolExecutor(max_workers=4)

        # Load food categories and Swiss dishes
        self._load_food_taxonomy()

    async def initialize(self):
        """Initialize the model and preprocessor"""
        try:
            logger.info("Initializing Food Recognition Model...")

            # Try to load fine-tuned model if exists
            if os.path.exists(self.settings.food_model_path or ""):
                await self._load_finetuned_model()
            else:
                await self._load_pretrained_model()

            # Setup image preprocessing
            self._setup_transforms()

            logger.success("Model initialized successfully")
        except Exception as e:
            logger.error(f"Model initialization failed: {e}")
            raise

    async def _load_pretrained_model(self):
        """Load pre-trained Vision Transformer model"""
        loop = asyncio.get_event_loop()

        def load_model():
            # Load Vision Transformer for food classification
            model = timm.create_model(
                'vit_base_patch16_224',
                pretrained=True,
                num_classes=len(self.food_categories)
            )
            model = model.to(self.device)
            model.eval()
            return model

        self.model = await loop.run_in_executor(self.executor, load_model)
        logger.info(f"Loaded pre-trained model on {self.device}")

    async def _load_finetuned_model(self):
        """Load fine-tuned model for food recognition"""
        loop = asyncio.get_event_loop()

        def load_model():
            checkpoint = torch.load(
                self.settings.food_model_path,
                map_location=self.device
            )

            model = timm.create_model(
                checkpoint.get('arch', 'vit_base_patch16_224'),
                num_classes=checkpoint['num_classes']
            )
            model.load_state_dict(checkpoint['state_dict'])
            model = model.to(self.device)
            model.eval()

            # Load saved categories
            if 'categories' in checkpoint:
                self.food_categories = checkpoint['categories']

            return model

        self.model = await loop.run_in_executor(self.executor, load_model)
        logger.info(f"Loaded fine-tuned model from {self.settings.food_model_path}")

    def _setup_transforms(self):
        """Setup image preprocessing transforms"""
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])

        # Additional augmentation for robust predictions
        self.augment_transform = transforms.Compose([
            transforms.RandomResizedCrop(224, scale=(0.8, 1.0)),
            transforms.RandomHorizontalFlip(p=0.5),
            transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])

    def _load_food_taxonomy(self):
        """Load food categories and Swiss specialties"""
        # Sample categories - in production, load from file
        self.food_categories = [
            # Swiss Specialties
            "Fondue", "Raclette", "Rösti", "Zürcher Geschnetzeltes",
            "Älplermagronen", "Birchermüesli", "Bündnerfleisch",
            "Engadiner Nusstorte", "Basler Läckerli", "Cheese Tart",

            # International Cuisine
            "Pizza", "Pasta", "Burger", "Sushi", "Ramen",
            "Pad Thai", "Curry", "Tacos", "Paella", "Risotto",

            # Common Dishes
            "Salad", "Soup", "Steak", "Fish", "Chicken",
            "Vegetables", "Sandwich", "Bread", "Dessert", "Fruit",

            # Add more categories as needed
        ]

        self.swiss_dishes = {
            "Fondue": {"cantons": ["VD", "FR", "VS"], "cheese_based": True},
            "Raclette": {"cantons": ["VS"], "cheese_based": True},
            "Rösti": {"cantons": ["BE", "ZH"], "potato_based": True},
            "Zürcher Geschnetzeltes": {"cantons": ["ZH"], "meat_based": True},
            "Älplermagronen": {"cantons": ["UR", "OW", "NW"], "pasta_based": True},
            "Bündnerfleisch": {"cantons": ["GR"], "meat_based": True},
            "Engadiner Nusstorte": {"cantons": ["GR"], "dessert": True},
            "Basler Läckerli": {"cantons": ["BS"], "dessert": True},
        }

    async def predict(self, image: Image.Image, top_k: int = 5) -> List[FoodPrediction]:
        """
        Predict food items in the image

        Args:
            image: PIL Image object
            top_k: Number of top predictions to return

        Returns:
            List of FoodPrediction objects
        """
        try:
            # Preprocess image
            input_tensor = self.transform(image).unsqueeze(0).to(self.device)

            # Run inference
            with torch.no_grad():
                outputs = self.model(input_tensor)
                probabilities = F.softmax(outputs, dim=1)

            # Get top-k predictions
            top_probs, top_indices = torch.topk(probabilities, top_k)

            predictions = []
            for i in range(top_k):
                idx = top_indices[0][i].item()
                prob = top_probs[0][i].item()

                if idx < len(self.food_categories):
                    dish_name = self.food_categories[idx]

                    # Check if it's a Swiss specialty
                    swiss_info = self.swiss_dishes.get(dish_name, {})

                    prediction = FoodPrediction(
                        dish_name=dish_name,
                        confidence=prob,
                        cuisine_type=self._determine_cuisine(dish_name),
                        category=self._determine_category(dish_name)
                    )
                    predictions.append(prediction)

            return predictions

        except Exception as e:
            logger.error(f"Prediction failed: {e}")
            raise

    async def predict_with_augmentation(
        self, image: Image.Image, num_augmentations: int = 5
    ) -> List[FoodPrediction]:
        """
        Predict with test-time augmentation for improved accuracy

        Args:
            image: PIL Image object
            num_augmentations: Number of augmented versions to average

        Returns:
            List of FoodPrediction objects with averaged confidence
        """
        all_predictions = []

        # Original prediction
        original_preds = await self.predict(image)
        all_predictions.append(original_preds)

        # Augmented predictions
        for _ in range(num_augmentations - 1):
            aug_tensor = self.augment_transform(image).unsqueeze(0).to(self.device)

            with torch.no_grad():
                outputs = self.model(aug_tensor)
                probabilities = F.softmax(outputs, dim=1)

            # Convert to predictions
            top_probs, top_indices = torch.topk(probabilities, 5)
            aug_preds = []

            for i in range(5):
                idx = top_indices[0][i].item()
                prob = top_probs[0][i].item()

                if idx < len(self.food_categories):
                    aug_preds.append(FoodPrediction(
                        dish_name=self.food_categories[idx],
                        confidence=prob,
                        cuisine_type=self._determine_cuisine(self.food_categories[idx]),
                        category=self._determine_category(self.food_categories[idx])
                    ))

            all_predictions.append(aug_preds)

        # Average predictions
        averaged_predictions = self._average_predictions(all_predictions)
        return averaged_predictions

    def _average_predictions(
        self, predictions_list: List[List[FoodPrediction]]
    ) -> List[FoodPrediction]:
        """Average multiple prediction sets"""
        dish_scores = {}

        for predictions in predictions_list:
            for pred in predictions:
                if pred.dish_name not in dish_scores:
                    dish_scores[pred.dish_name] = {
                        'confidence': [],
                        'cuisine_type': pred.cuisine_type,
                        'category': pred.category
                    }
                dish_scores[pred.dish_name]['confidence'].append(pred.confidence)

        # Calculate average confidence
        averaged = []
        for dish_name, data in dish_scores.items():
            avg_confidence = np.mean(data['confidence'])
            averaged.append(FoodPrediction(
                dish_name=dish_name,
                confidence=avg_confidence,
                cuisine_type=data['cuisine_type'],
                category=data['category']
            ))

        # Sort by confidence
        averaged.sort(key=lambda x: x.confidence, reverse=True)
        return averaged[:5]

    def _determine_cuisine(self, dish_name: str) -> str:
        """Determine cuisine type from dish name"""
        cuisine_mapping = {
            "Fondue": "Swiss",
            "Raclette": "Swiss",
            "Rösti": "Swiss",
            "Zürcher Geschnetzeltes": "Swiss",
            "Älplermagronen": "Swiss",
            "Birchermüesli": "Swiss",
            "Bündnerfleisch": "Swiss",
            "Engadiner Nusstorte": "Swiss",
            "Basler Läckerli": "Swiss",
            "Pizza": "Italian",
            "Pasta": "Italian",
            "Risotto": "Italian",
            "Sushi": "Japanese",
            "Ramen": "Japanese",
            "Pad Thai": "Thai",
            "Curry": "Indian",
            "Tacos": "Mexican",
            "Paella": "Spanish",
            "Burger": "American",
        }
        return cuisine_mapping.get(dish_name, "International")

    def _determine_category(self, dish_name: str) -> str:
        """Determine food category"""
        category_mapping = {
            "Birchermüesli": "Breakfast",
            "Engadiner Nusstorte": "Dessert",
            "Basler Läckerli": "Dessert",
            "Salad": "Appetizer",
            "Soup": "Appetizer",
            "Fondue": "Main Course",
            "Raclette": "Main Course",
            "Pizza": "Main Course",
            "Pasta": "Main Course",
            "Steak": "Main Course",
        }
        return category_mapping.get(dish_name, "Main Course")

    async def extract_visual_features(self, image: Image.Image) -> np.ndarray:
        """Extract visual features for similarity search"""
        with torch.no_grad():
            input_tensor = self.transform(image).unsqueeze(0).to(self.device)

            # Get features from the last hidden layer
            features = self.model.forward_features(input_tensor)

            # Global average pooling
            if len(features.shape) == 3:
                features = features.mean(dim=1)

            return features.cpu().numpy()

    async def generate_recommendations(
        self,
        preferences: Dict[str, Any],
        meal_type: str,
        canton: Optional[str] = None,
        exclude_allergens: List[str] = [],
        dietary_restrictions: List[str] = []
    ) -> List[Dict[str, Any]]:
        """Generate personalized food recommendations"""

        recommendations = []

        # Filter dishes based on constraints
        eligible_dishes = []
        for dish in self.food_categories:
            # Check Swiss regional preference
            if canton and dish in self.swiss_dishes:
                if canton not in self.swiss_dishes[dish].get("cantons", []):
                    continue

            # Check dietary restrictions
            if "vegetarian" in dietary_restrictions:
                if self.swiss_dishes.get(dish, {}).get("meat_based", False):
                    continue

            eligible_dishes.append(dish)

        # Score and rank dishes based on preferences
        for dish in eligible_dishes:
            score = self._calculate_preference_score(dish, preferences)

            recommendations.append({
                "dish_id": f"dish_{dish.lower().replace(' ', '_')}",
                "dish_name": dish,
                "cuisine_type": self._determine_cuisine(dish),
                "category": self._determine_category(dish),
                "preference_score": score,
                "swiss_specialty": dish in self.swiss_dishes
            })

        # Sort by score
        recommendations.sort(key=lambda x: x["preference_score"], reverse=True)

        return recommendations

    def _calculate_preference_score(
        self, dish: str, preferences: Dict[str, Any]
    ) -> float:
        """Calculate preference score for a dish"""
        score = 0.5  # Base score

        # Cuisine preference
        cuisine = self._determine_cuisine(dish)
        if cuisine in preferences.get("preferred_cuisines", []):
            score += 0.2

        # Swiss specialty bonus
        if dish in self.swiss_dishes and preferences.get("prefer_local", False):
            score += 0.15

        # Category matching for meal type
        category = self._determine_category(dish)
        if category.lower() == preferences.get("meal_type", "").lower():
            score += 0.1

        return min(score, 1.0)

    async def fine_tune(
        self,
        train_dataset,
        val_dataset,
        epochs: int = 10,
        learning_rate: float = 1e-4
    ):
        """Fine-tune the model on custom dataset"""
        # Implementation for fine-tuning
        # This would include training loop, validation, and saving
        pass

    def cleanup(self):
        """Cleanup resources"""
        if self.executor:
            self.executor.shutdown(wait=True)
        if self.model:
            del self.model
        torch.cuda.empty_cache()