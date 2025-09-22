try:
    from typedb.driver import TypeDB, SessionType, TransactionType
    TYPEDB_AVAILABLE = True
except ImportError:
    TYPEDB_AVAILABLE = False
    TypeDB = None
    SessionType = None
    TransactionType = None

from typing import List, Dict, Any, Optional
from loguru import logger
import asyncio
from datetime import datetime


class TypeDBClient:
    """
    TypeDB client for TasteConnect knowledge graph
    Handles all interactions with the TypeDB database
    """

    def __init__(self, settings):
        self.settings = settings
        self.driver = None
        self.connected = False

    async def connect(self):
        """Establish connection to TypeDB"""
        if not TYPEDB_AVAILABLE:
            logger.warning("TypeDB driver not available - running in mock mode")
            self.connected = False
            return

        try:
            self.driver = TypeDB.core_driver(self.settings.typedb_server)

            # Test connection
            with self.driver.session(self.settings.typedb_database, SessionType.DATA) as session:
                with session.transaction(TransactionType.READ) as tx:
                    # Simple test query
                    tx.query.match("match $x isa entity; limit 1;")

            self.connected = True
            logger.success(f"Connected to TypeDB at {self.settings.typedb_server}")

        except Exception as e:
            logger.warning(f"TypeDB connection failed, running in mock mode: {e}")
            self.connected = False

    async def disconnect(self):
        """Close TypeDB connection"""
        if self.driver:
            self.driver.close()
            self.connected = False
            logger.info("Disconnected from TypeDB")

    def is_connected(self) -> bool:
        """Check if connected to TypeDB"""
        return self.connected

    async def get_dish_info(self, dish_name: str, language: str = "de") -> Dict[str, Any]:
        """
        Get dish information from knowledge graph

        Args:
            dish_name: Name of the dish
            language: Language for response

        Returns:
            Dictionary with dish information
        """
        try:
            with self.driver.session(self.settings.typedb_database, SessionType.DATA) as session:
                with session.transaction(TransactionType.READ) as tx:
                    query = """
                        match
                        $dish isa dish, has name $name;
                        $name = "%s";
                        fetch
                        $dish: name, description, cuisine-type, price,
                               preparation-time, calories, allergens,
                               dietary-tags, seasonality, availability-status;
                    """ % dish_name

                    result = tx.query.fetch(query)
                    dish_data = {}

                    for item in result:
                        dish_json = item.to_json()
                        dish_attrs = dish_json.get("dish", {})

                        dish_data = {
                            "name": self._get_attribute_value(dish_attrs, "name"),
                            "description": self._translate(
                                self._get_attribute_value(dish_attrs, "description"),
                                language
                            ),
                            "cuisine_type": self._get_attribute_value(dish_attrs, "cuisine-type"),
                            "price": self._get_attribute_value(dish_attrs, "price"),
                            "preparation_time": self._get_attribute_value(dish_attrs, "preparation-time"),
                            "calories": self._get_attribute_value(dish_attrs, "calories"),
                            "allergens": self._get_attribute_values(dish_attrs, "allergens"),
                            "dietary_tags": self._get_attribute_values(dish_attrs, "dietary-tags"),
                            "seasonality": self._get_attribute_value(dish_attrs, "seasonality"),
                            "availability_status": self._get_attribute_value(dish_attrs, "availability-status")
                        }
                        break

                    # Get ingredients
                    if dish_data:
                        dish_data["ingredients"] = await self._get_dish_ingredients(dish_name, session)
                        dish_data["swiss_origin"] = await self._check_swiss_origin(dish_name, session)

                    return dish_data

        except Exception as e:
            logger.error(f"Failed to get dish info: {e}")
            return {}

    async def _get_dish_ingredients(self, dish_name: str, session) -> List[str]:
        """Get ingredients for a dish"""
        ingredients = []

        try:
            with session.transaction(TransactionType.READ) as tx:
                query = """
                    match
                    $dish isa dish, has name "%s";
                    $rel (dish: $dish, ingredient: $ing) isa contains;
                    $ing isa ingredient, has name $ing_name;
                    get $ing_name;
                """ % dish_name

                result = tx.query.get(query)

                for answer in result:
                    ing_name = answer.get("ing_name")
                    if ing_name and ing_name.as_string():
                        ingredients.append(ing_name.as_string())

        except Exception as e:
            logger.error(f"Failed to get ingredients: {e}")

        return ingredients

    async def _check_swiss_origin(self, dish_name: str, session) -> bool:
        """Check if dish is Swiss origin"""
        swiss_dishes = [
            "Fondue", "Raclette", "Rösti", "Zürcher Geschnetzeltes",
            "Älplermagronen", "Birchermüesli", "Bündnerfleisch",
            "Engadiner Nusstorte", "Basler Läckerli"
        ]
        return dish_name in swiss_dishes

    async def get_allergens(self, dish_name: str) -> List[str]:
        """Get allergen information for a dish"""
        allergens = []

        try:
            with self.driver.session(self.settings.typedb_database, SessionType.DATA) as session:
                with session.transaction(TransactionType.READ) as tx:
                    # Get allergens from dish attributes
                    query = """
                        match
                        $dish isa dish, has name "%s", has allergens $allergen;
                        get $allergen;
                    """ % dish_name

                    result = tx.query.get(query)
                    for answer in result:
                        allergen = answer.get("allergen")
                        if allergen and allergen.as_string():
                            allergens.append(allergen.as_string())

                    # Also get allergens from ingredients
                    ingredient_query = """
                        match
                        $dish isa dish, has name "%s";
                        $rel (dish: $dish, ingredient: $ing) isa contains;
                        $ing isa ingredient, has allergen-type $allergen;
                        get $allergen;
                    """ % dish_name

                    ing_result = tx.query.get(ingredient_query)
                    for answer in ing_result:
                        allergen = answer.get("allergen")
                        if allergen and allergen.as_string():
                            allergens.append(allergen.as_string())

        except Exception as e:
            logger.error(f"Failed to get allergens: {e}")

        return list(set(allergens))  # Remove duplicates

    async def get_wine_pairings(self, dish_name: str) -> List[Dict[str, Any]]:
        """Get wine pairing suggestions"""
        # For now, return Swiss wine suggestions based on dish type
        swiss_wines = {
            "Fondue": [
                {"wine_name": "Chasselas", "wine_type": "White", "region": "Lavaux", "swiss_wine": True},
                {"wine_name": "Fendant", "wine_type": "White", "region": "Valais", "swiss_wine": True}
            ],
            "Raclette": [
                {"wine_name": "Humagne Blanche", "wine_type": "White", "region": "Valais", "swiss_wine": True},
                {"wine_name": "Petite Arvine", "wine_type": "White", "region": "Valais", "swiss_wine": True}
            ],
            "Zürcher Geschnetzeltes": [
                {"wine_name": "Pinot Noir", "wine_type": "Red", "region": "Graubünden", "swiss_wine": True},
                {"wine_name": "Räuschling", "wine_type": "White", "region": "Zürich", "swiss_wine": True}
            ]
        }

        return swiss_wines.get(dish_name, [
            {"wine_name": "Chasselas", "wine_type": "White", "region": "Swiss", "swiss_wine": True}
        ])

    async def get_user_preferences(self, user_id: str) -> Dict[str, Any]:
        """Get user preferences from knowledge graph"""
        try:
            with self.driver.session(self.settings.typedb_database, SessionType.DATA) as session:
                with session.transaction(TransactionType.READ) as tx:
                    query = """
                        match
                        $person isa person, has person-id "%s";
                        fetch
                        $person: dietary-restrictions, allergens,
                                taste-profile, preferred-language;
                    """ % user_id

                    result = tx.query.fetch(query)
                    preferences = {}

                    for item in result:
                        person_json = item.to_json()
                        person_attrs = person_json.get("person", {})

                        preferences = {
                            "dietary_restrictions": self._get_attribute_values(
                                person_attrs, "dietary-restrictions"
                            ),
                            "allergens": self._get_attribute_values(person_attrs, "allergens"),
                            "taste_profile": self._get_attribute_value(person_attrs, "taste-profile"),
                            "preferred_language": self._get_attribute_value(
                                person_attrs, "preferred-language"
                            )
                        }
                        break

                    # Get preferred cuisines from past dining
                    if preferences:
                        preferences["preferred_cuisines"] = await self._get_preferred_cuisines(
                            user_id, session
                        )

                    return preferences

        except Exception as e:
            logger.error(f"Failed to get user preferences: {e}")
            return {}

    async def _get_preferred_cuisines(self, user_id: str, session) -> List[str]:
        """Get user's preferred cuisines based on history"""
        cuisines = []

        try:
            with session.transaction(TransactionType.READ) as tx:
                query = """
                    match
                    $person isa person, has person-id "%s";
                    $dining (guest: $person, venue: $restaurant) isa dining,
                            has satisfaction-rating $rating;
                    $rating > 4.0;
                    $restaurant isa restaurant, has cuisine-type $cuisine;
                    get $cuisine;
                    group $cuisine; count;
                    sort count desc;
                    limit 5;
                """ % user_id

                result = tx.query.get_aggregate(query)
                for answer in result:
                    cuisine_group = answer.owner()
                    if cuisine_group and cuisine_group.as_string():
                        cuisines.append(cuisine_group.as_string())

        except Exception as e:
            logger.error(f"Failed to get preferred cuisines: {e}")

        return cuisines

    async def calculate_recommendation_score(self, user_id: str, dish_id: str) -> float:
        """Calculate personalized recommendation score"""
        try:
            with self.driver.session(self.settings.typedb_database, SessionType.DATA) as session:
                with session.transaction(TransactionType.READ) as tx:
                    # Use TypeDB function if available
                    query = """
                        match
                        $person isa person, has person-id "%s";
                        $dish isa dish, has dish-id "%s";
                        ?score = recommendation-score($person, $dish);
                        get ?score;
                    """ % (user_id, dish_id)

                    result = tx.query.get(query)
                    for answer in result:
                        score = answer.get("score")
                        if score and score.as_double():
                            return score.as_double()

        except Exception as e:
            logger.error(f"Failed to calculate recommendation score: {e}")

        # Fallback to simple scoring
        return 0.5

    async def get_sustainability_score(self, dish_name: str) -> float:
        """Get sustainability score for a dish"""
        try:
            with self.driver.session(self.settings.typedb_database, SessionType.DATA) as session:
                with session.transaction(TransactionType.READ) as tx:
                    # Count local ingredients
                    query = """
                        match
                        $dish isa dish, has name "%s";
                        $rel (dish: $dish, ingredient: $ing) isa contains;
                        $ing isa ingredient, has swiss-origin true;
                        get $ing; count;
                    """ % dish_name

                    local_count = 0
                    result = tx.query.get_aggregate(query)
                    for answer in result:
                        local_count = answer.as_long()

                    # Get total ingredients
                    total_query = """
                        match
                        $dish isa dish, has name "%s";
                        $rel (dish: $dish, ingredient: $ing) isa contains;
                        get $ing; count;
                    """ % dish_name

                    total_count = 1  # Avoid division by zero
                    total_result = tx.query.get_aggregate(total_query)
                    for answer in total_result:
                        total_count = max(answer.as_long(), 1)

                    # Calculate sustainability score
                    return min(local_count / total_count + 0.3, 1.0)

        except Exception as e:
            logger.error(f"Failed to get sustainability score: {e}")
            return 0.5

    async def get_regional_variations(self, dish_name: str, canton: str) -> List[Dict[str, Any]]:
        """Get regional variations of a dish"""
        # Simplified implementation - in production would query TypeDB
        variations = {
            "Fondue": {
                "VD": {"name": "Fondue Vaudoise", "difference": "With Gruyère and Vacherin"},
                "FR": {"name": "Fondue Moitié-Moitié", "difference": "Half Gruyère, half Vacherin"},
                "VS": {"name": "Fondue Valaisanne", "difference": "With local Valais cheese"}
            },
            "Rösti": {
                "BE": {"name": "Berner Rösti", "difference": "With bacon and onions"},
                "ZH": {"name": "Zürcher Rösti", "difference": "Plain, crispy style"}
            }
        }

        dish_variations = variations.get(dish_name, {})
        canton_variation = dish_variations.get(canton)

        if canton_variation:
            return [{
                "canton": canton,
                "variation_name": canton_variation["name"],
                "description": canton_variation["difference"],
                "differences": [canton_variation["difference"]]
            }]

        return []

    async def store_recognition(self, image_hash: int, predictions: List[Dict[str, Any]]):
        """Store food recognition results for learning"""
        try:
            with self.driver.session(self.settings.typedb_database, SessionType.DATA) as session:
                with session.transaction(TransactionType.WRITE) as tx:
                    # Store recognition event
                    timestamp = datetime.utcnow().isoformat()

                    for pred in predictions[:1]:  # Store top prediction
                        query = """
                            insert
                            $recognition isa entity,
                                has created-at "%s";
                        """ % timestamp

                        tx.query.insert(query)

                    tx.commit()

        except Exception as e:
            logger.error(f"Failed to store recognition: {e}")

    def _get_attribute_value(self, attributes: Dict, key: str) -> Any:
        """Extract single attribute value"""
        attr = attributes.get(key, [])
        if isinstance(attr, list) and attr:
            return attr[0].get("value") if isinstance(attr[0], dict) else attr[0]
        return None

    def _get_attribute_values(self, attributes: Dict, key: str) -> List[Any]:
        """Extract multiple attribute values"""
        attr = attributes.get(key, [])
        if isinstance(attr, list):
            return [a.get("value") if isinstance(a, dict) else a for a in attr]
        return []

    def _translate(self, text: str, language: str) -> str:
        """Translate text to target language"""
        # Simplified - in production would use translation service
        translations = {
            "de": text,
            "fr": text,  # Would translate to French
            "it": text,  # Would translate to Italian
            "en": text   # Would translate to English
        }
        return translations.get(language, text)