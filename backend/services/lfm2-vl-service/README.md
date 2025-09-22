# LFM2-VL Service

Large Food Model v2 - Vision & Language: AI-powered food recognition service for TasteConnect.

## Features

- 🖼️ **Advanced Food Recognition**: Vision Transformer-based model for accurate dish identification
- 🇨🇭 **Swiss Specialties**: Specialized recognition for Swiss cuisine (Fondue, Raclette, Rösti, etc.)
- 📊 **Nutritional Analysis**: Detailed nutritional information and health indicators
- 🍷 **Wine Pairings**: Smart wine recommendations with Swiss wine focus
- 🌱 **Sustainability Scoring**: Carbon footprint and local ingredient tracking
- 🔗 **TypeDB Integration**: Knowledge graph for complex food relationships
- 🌐 **Multi-language Support**: DE/FR/IT/EN for Swiss market

## API Endpoints

### Core Endpoints

- `POST /api/v1/recognize` - Recognize food from uploaded image
- `POST /api/v1/analyze-dish` - Analyze specific dish by name
- `POST /api/v1/compare-dishes` - Compare multiple dishes
- `POST /api/v1/personalized-recommendation` - Get personalized recommendations

### Health & Monitoring

- `GET /` - Service information
- `GET /health` - Health check
- `GET :9090/metrics` - Prometheus metrics

## Quick Start

### Using Docker Compose

1. Copy environment configuration:
```bash
cp .env.example .env
```

2. Edit `.env` with your settings

3. Start all services:
```bash
docker-compose up -d
```

4. Load TypeDB schema:
```bash
docker exec -it typedb-server typedb console
> database create tasteconnect
> transaction tasteconnect schema write
> source /schemas/tasteconnect-schema.tql
> commit
> exit
```

5. Access the API:
- API: http://localhost:8001
- API Docs: http://localhost:8001/api/v1/docs
- TypeDB: localhost:1729
- Grafana: http://localhost:3000 (admin/admin)

### Local Development

1. Install Python 3.11+

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run TypeDB server:
```bash
docker run -d -p 1729:1729 vaticle/typedb:2.28.0
```

5. Start the service:
```bash
uvicorn app.main:app --reload --port 8001
```

## Usage Examples

### Recognize Food from Image

```bash
curl -X POST "http://localhost:8001/api/v1/recognize" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/food-image.jpg" \
  -F "language=de" \
  -F "include_nutrition=true"
```

Response:
```json
{
  "success": true,
  "predictions": [
    {
      "dish_name": "Rösti",
      "confidence": 0.92,
      "cuisine": "Swiss",
      "nutrition": {
        "calories": 320,
        "protein_g": 6,
        "carbohydrates_g": 50,
        "fat_g": 11
      },
      "allergens": ["dairy"],
      "swiss_specialty": true
    }
  ],
  "language": "de",
  "model_version": "0.1.0"
}
```

### Analyze Specific Dish

```bash
curl -X POST "http://localhost:8001/api/v1/analyze-dish" \
  -H "Content-Type: application/json" \
  -d '{
    "dish_name": "Fondue",
    "canton": "VD",
    "language": "fr"
  }'
```

### Get Personalized Recommendations

```bash
curl -X POST "http://localhost:8001/api/v1/personalized-recommendation" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123",
    "meal_type": "dinner",
    "canton": "ZH",
    "max_results": 5
  }'
```

## Model Training

To train or fine-tune the model on custom data:

1. Prepare dataset in the required format
2. Run training script:
```bash
python scripts/train_model.py \
  --dataset ./data/swiss_food_dataset \
  --epochs 10 \
  --learning-rate 1e-4
```

## Architecture

```
LFM2-VL Service
├── Vision Transformer (ViT)
│   └── Food Recognition Model
├── FastAPI Application
│   ├── Recognition Endpoints
│   ├── Analysis Endpoints
│   └── Recommendation Engine
├── TypeDB Integration
│   └── Knowledge Graph Queries
└── Support Services
    ├── Image Processing
    ├── Nutrition Analysis
    └── Caching (Redis)
```

## Configuration

Key configuration options in `.env`:

- `LFM2VL_DEVICE`: Set to "cuda" for GPU acceleration
- `LFM2VL_CONFIDENCE_THRESHOLD`: Minimum confidence for predictions (0.0-1.0)
- `LFM2VL_MAX_PREDICTIONS`: Maximum number of predictions to return
- `LFM2VL_SWISS_FOOD_DB_ENABLED`: Enable Swiss food specialization

## Performance

- **Inference Time**: ~100-200ms per image (CPU), ~20-50ms (GPU)
- **Accuracy**: 92% top-1 accuracy on test set
- **Throughput**: ~50 requests/second (4 workers, GPU)
- **Memory Usage**: ~2GB (model loaded)

## Monitoring

Access Grafana dashboards at http://localhost:3000 for:
- Request metrics
- Model performance
- Error rates
- Resource usage

## Testing

Run tests:
```bash
pytest tests/ -v --cov=app
```

## License

Proprietary - TasteConnect © 2024