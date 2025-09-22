# TasteConnect Microservices

Collection of microservices for the TasteConnect ecosystem.

## Services Overview

### 1. Reservation Service
**Path**: `./reservation-service/`
**Purpose**: Handle table reservations, availability checking, and booking management
**Tech Stack**: NestJS, TypeScript, PostgreSQL, TypeDB
**Key Features**:
- Real-time availability checking
- Smart table allocation based on guest preferences
- Integration with restaurant capacity management
- Reservation confirmation and reminders

### 2. Payment Service
**Path**: `./payment-service/`
**Purpose**: Process payments through various Swiss payment methods
**Tech Stack**: NestJS, TypeScript, TWINT SDK, SIX Payment API
**Key Features**:
- TWINT integration (mandatory for Swiss market)
- Credit card processing via SIX Payment Services
- PostFinance Card support
- Secure payment tokenization
- Refund and dispute handling

### 3. Recommendation Service
**Path**: `./recommendation-service/`
**Purpose**: AI-powered menu recommendations using LFM2-VL
**Tech Stack**: Python, FastAPI, TypeDB, TensorFlow/PyTorch
**Key Features**:
- LFM2-VL (Large Food Model v2) integration
- Visual dish recognition and analysis
- Personalized recommendations based on preferences
- Allergen and dietary restriction filtering
- Continuous learning from user feedback

### 4. Restaurant Service
**Path**: `./restaurant-service/`
**Purpose**: Manage restaurant profiles, menus, and operational data
**Tech Stack**: NestJS, TypeScript, PostgreSQL, TypeDB
**Key Features**:
- Restaurant profile management
- Menu and pricing management
- Kitchen capacity and timing information
- Staff and table management
- Operating hours and special events

### 5. Notification Service
**Path**: `./notification-service/`
**Purpose**: Handle all communications with users and restaurants
**Tech Stack**: NestJS, TypeScript, Firebase, Email providers
**Key Features**:
- Push notifications for mobile apps
- SMS notifications for reservations
- Email confirmations and receipts
- Multi-language support (DE/FR/IT/EN)
- Notification preferences and scheduling

## Development Standards

Each service follows these conventions:
- NestJS framework with TypeScript
- GraphQL API with Apollo Server
- Jest for unit and integration testing
- ESLint + Prettier for code formatting
- Docker containerization
- Health checks and monitoring endpoints
- Structured logging with correlation IDs

## Inter-Service Communication

- **Synchronous**: GraphQL Federation for client-facing APIs
- **Asynchronous**: RabbitMQ for event-driven communication
- **Data Sharing**: TypeDB knowledge graph for complex relationships

## Getting Started

1. Choose a service directory
2. Copy the service template or initialize with NestJS CLI
3. Configure environment variables
4. Set up database connections (PostgreSQL + TypeDB)
5. Implement service-specific business logic
6. Add tests and documentation