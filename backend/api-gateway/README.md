# API Gateway Configuration

Kong API Gateway configuration for TasteConnect microservices.

## Setup

Kong gateway with the following features:
- Rate limiting
- JWT authentication
- Request/response logging
- Service discovery
- Load balancing

## Configuration Files

- `kong.yml`: Declarative configuration
- `docker-compose.yml`: Kong + PostgreSQL setup
- `plugins/`: Custom Kong plugins if needed

## Services Routing

```yaml
services:
  - name: reservation-service
    url: http://reservation-service:3000
    routes:
      - name: reservations
        paths: ["/api/reservations"]

  - name: payment-service
    url: http://payment-service:3000
    routes:
      - name: payments
        paths: ["/api/payments"]

  - name: recommendation-service
    url: http://recommendation-service:3000
    routes:
      - name: recommendations
        paths: ["/api/recommendations"]
```

## Development

```bash
docker-compose up -d        # Start Kong + DB
kong config db_import kong.yml  # Load configuration
```