# TypeDB Schemas

TypeDB schema definitions for the TasteConnect knowledge graph.

## Overview

TypeDB serves as the central knowledge graph for TasteConnect, modeling complex relationships between:
- Guests and their preferences
- Restaurants and their offerings
- Dishes and their ingredients
- Chefs and their specializations
- Dining experiences and feedback

## Schema Files

- `schema.tql`: Main schema definition
- `data/`: Sample data and migrations
- `queries/`: Common query patterns
- `rules/`: Inference rules for recommendations

## Core Entities

### Person
- Guest profiles with preferences
- Chef profiles with specializations
- Staff members

### Restaurant
- Restaurant profiles and metadata
- Location and operational information
- Cuisine types and specializations

### Dish
- Menu items with detailed information
- Ingredients and nutritional data
- Preparation methods and allergens

### Ingredients
- Individual ingredients with properties
- Allergen information
- Nutritional values

## Core Relations

### Dining
- Guest visits to restaurants
- Ratings and feedback
- Order history

### Preference
- Guest food preferences
- Dietary restrictions
- Taste profiles

### Recommendation
- AI-generated menu suggestions
- Confidence scores and reasoning
- User feedback on recommendations

## Development

### Loading Schema
```bash
typedb console
> database create tasteconnect
> transaction tasteconnect schema write
> source schema.tql
> commit
```

### Running Queries
```bash
typedb console
> transaction tasteconnect data read
> match $person isa person; get;
```

### Data Migration
```bash
# Load sample data
typedb console --command="transaction tasteconnect data write" < data/sample-data.tql
```

## Query Examples

Common patterns for the recommendation engine and business logic are documented in the `queries/` directory.