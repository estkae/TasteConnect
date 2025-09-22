# TasteConnect Architecture Overview

## System Architecture

TasteConnect uses a microservices architecture with TypeDB as the central knowledge graph and Flutter for mobile applications.

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Mobile App    │    │ Restaurant Web  │    │ Kitchen Display │
│   (Flutter)     │    │   (Next.js)     │    │   (Electron)    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │              ┌────────┴────────┐             │
         └──────────────▶│   API Gateway   │◀────────────┘
                        │     (Kong)      │
                        └────────┬────────┘
                                 │
    ┌────────────────────────────┼────────────────────────────┐
    │                            │                            │
    ▼                            ▼                            ▼
┌─────────┐              ┌──────────────┐           ┌──────────────┐
│Reserv.  │              │   Payment    │           │Recommend.    │
│Service  │              │   Service    │           │Service       │
│(NestJS) │              │  (NestJS)    │           │(Python)      │
└─────────┘              └──────────────┘           └──────────────┘
    │                            │                            │
    │                            │                            │
    ▼                            ▼                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                        TypeDB Knowledge Graph                   │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────────────────┐│
│  │ Guests  │  │Restaurants│ │ Dishes  │  │    Preferences      ││
│  │         │  │          │  │         │  │                     ││
│  └─────────┘  └─────────┘  └─────────┘  └─────────────────────┘│
└─────────────────────────────────────────────────────────────────┘
```

## Key Components

### Frontend Applications
- **Mobile App (Flutter)**: Guest-facing application for reservations and ordering
- **Restaurant Dashboard (Next.js)**: Web interface for restaurant management
- **Kitchen Display (Electron)**: Real-time order display for kitchen staff

### API Layer
- **Kong API Gateway**: Traffic routing, authentication, rate limiting
- **GraphQL Federation**: Unified API across microservices
- **REST APIs**: Legacy integration support

### Microservices
- **Reservation Service**: Table management and booking logic
- **Payment Service**: TWINT, SIX Payment, and card processing
- **Recommendation Service**: LFM2-VL AI model for personalized suggestions
- **Restaurant Service**: Menu and profile management
- **Notification Service**: Multi-channel communication

### Data Layer
- **TypeDB**: Knowledge graph for complex relationships and reasoning
- **PostgreSQL**: Transactional data for each microservice
- **Redis**: Caching and session management
- **MinIO**: Object storage for images and documents

### Infrastructure
- **Kubernetes**: Container orchestration
- **RabbitMQ**: Asynchronous messaging between services
- **Swiss Datacenters**: Local hosting for data compliance

## Design Principles

### Domain-Driven Design
Each microservice owns its domain and data, communicating through well-defined APIs.

### Event-Driven Architecture
Services communicate asynchronously through domain events for loose coupling.

### CQRS Pattern
Separate read and write models optimize for different use cases.

### Swiss-First Design
All components designed with Swiss market requirements in mind:
- TWINT payment integration
- Multi-language support (DE/FR/IT/EN)
- DSG data protection compliance
- Local data residency

## Technology Choices

### Why TypeDB?
- Native support for complex relationships (guest preferences, restaurant offerings)
- Built-in reasoning and inference capabilities
- Graph query language ideal for recommendation algorithms
- Strong consistency guarantees

### Why Flutter?
- Single codebase for iOS and Android
- Native performance with hot reload
- Strong Swiss developer community
- Excellent TWINT SDK integration

### Why NestJS?
- TypeScript-first approach
- Excellent GraphQL support
- Built-in microservices capabilities
- Strong testing ecosystem

## Scalability Considerations

### Horizontal Scaling
- Stateless microservices enable easy horizontal scaling
- TypeDB clustering for database scalability
- Redis clustering for cache distribution

### Performance Optimization
- CDN for static assets
- GraphQL query optimization
- Database query caching
- Image optimization and lazy loading

### Monitoring and Observability
- Distributed tracing across services
- Centralized logging with correlation IDs
- Health checks and alerting
- Performance metrics and dashboards