# TasteConnect Backend Services

Microservices architecture for the TasteConnect ecosystem.

## Architecture

- **Framework**: NestJS with TypeScript
- **API**: GraphQL (Apollo Server) + REST
- **Database**: TypeDB (Knowledge Graph) + PostgreSQL (Transactional)
- **Message Queue**: RabbitMQ
- **Cache**: Redis Cluster
- **API Gateway**: Kong

## Services

### Core Services
- **reservation-service**: Table reservations and availability management
- **payment-service**: Payment processing (TWINT, SIX Payment, Cards)
- **recommendation-service**: AI-powered menu recommendations (LFM2-VL)
- **restaurant-service**: Restaurant profiles and menu management
- **notification-service**: Push notifications and communications

### Infrastructure
- **api-gateway**: Kong configuration and routing
- **typedb-schemas**: TypeDB schema definitions and migrations

## Development

Each service follows the same development pattern:

```bash
cd backend/services/<service-name>
npm install                 # Install dependencies
npm run dev                # Run in development mode
npm run build              # Build for production
npm run test               # Run tests
npm run test:e2e          # Run E2E tests
npm run lint               # Run ESLint
npm run typecheck         # TypeScript type checking
```

## Docker

Each service includes Docker configuration:

```bash
docker build -t tasteconnect/<service-name> .
docker run -p 3000:3000 tasteconnect/<service-name>
```

## Environment

Copy `.env.example` to `.env` and configure:
- Database connections
- External API keys (TWINT, payment providers)
- JWT secrets
- Redis/RabbitMQ connections