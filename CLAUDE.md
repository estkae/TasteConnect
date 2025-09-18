# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

TasteConnect is an intelligent gastronomic ecosystem that connects guests and restaurants through AI-powered personalization and a TypeDB-based knowledge database. The system is specifically designed for the Swiss market with multi-language support (DE/FR/IT/EN).

## Technology Stack

### Mobile Applications
- **Framework**: Flutter 3.x (iOS/Android cross-platform)
- **State Management**: Riverpod 2.x, Flutter Hooks
- **Key Libraries**: dio (HTTP), get_it (DI), flutter_bloc, cached_network_image

### Backend Services
- **Core**: Node.js with TypeScript, NestJS Framework
- **API**: GraphQL (Apollo Server), REST for legacy integrations
- **Microservices Architecture**:
  - Reservation Service (Node.js)
  - Payment Service (Node.js + TWINT/Stripe SDK)
  - Recommendation Engine (Python + FastAPI)
  - Restaurant Management Service (Node.js)
  - Notification Service (Node.js + Firebase)

### Database & AI
- **Knowledge Database**: TypeDB for complex relationships and knowledge graph
- **AI Model**: LFM2-VL (Large Food Model v2 - Vision & Language) for dish recognition and recommendations
- **Caching**: Redis Cluster
- **Message Queue**: RabbitMQ
- **Object Storage**: MinIO (S3-compatible)

### Infrastructure
- **Cloud**: Swiss-based datacenters (Exoscale, CloudSigma)
- **Container Orchestration**: Kubernetes
- **API Gateway**: Kong with rate limiting and JWT authentication

## Project Structure

```
TasteConnect/
├── apps/                        # Applications (to be created)
│   ├── mobile/                  # Flutter App
│   ├── restaurant-dashboard/    # Restaurant Management Web App
│   └── kitchen-display/         # Kitchen Display System
├── backend/                     # Backend Services (to be created)
│   ├── api-gateway/            # Kong API Gateway configuration
│   ├── services/               # Microservices
│   └── typedb-schemas/         # TypeDB schema definitions
└── docs/                       # Documentation (to be created)
```

## Development Commands

Since the project is in initialization phase, specific commands will be added as components are created:

### Flutter Development (once mobile app is created)
```bash
cd apps/mobile
flutter pub get              # Install dependencies
flutter run                  # Run app in development
flutter build apk            # Build Android APK
flutter build ios            # Build iOS app
flutter test                 # Run tests
flutter analyze              # Run static analysis
```

### Backend Development (once services are created)
```bash
cd backend/services/<service-name>
npm install                  # Install dependencies
npm run dev                  # Run in development mode
npm run build               # Build for production
npm run test                # Run tests
npm run test:e2e           # Run end-to-end tests
npm run lint                # Run ESLint
npm run typecheck          # Run TypeScript type checking
```

### TypeDB Operations (once schemas are created)
```bash
typedb console              # Open TypeDB console
typedb server start         # Start TypeDB server
# Load schema: typedb console --command="transaction <database> schema write" < backend/typedb-schemas/schema.tql
```

## Key Integration Points

### Swiss Market Specifics
- **Payment Systems**: TWINT (mandatory), SIX Payment Services, PostFinance Card
- **POS Systems**: Lightspeed Restaurant, ready2order, Paymash, SIDES
- **Languages**: German, French, Italian, English (Romansh optional)
- **Data Protection**: DSG-compliant (Swiss Data Protection Act)

### TypeDB Schema Core Concepts
- **Entities**: person, restaurant, dish, chef
- **Relations**: dining, preference, recommendation, employment
- **Attributes**: dietary restrictions, allergens, taste preferences, ratings

## Current Status

**Phase**: Project Initialization

**Next Implementation Steps**:
1. Set up TypeDB schema for knowledge graph
2. Initialize Flutter mobile app structure
3. Create NestJS backend API framework
4. Implement LFM2-VL prototype for food recognition

## Architecture Decisions

### Why TypeDB
- Complex relationship modeling for food preferences and restaurant data
- Native support for reasoning and inference
- Efficient graph traversal for recommendations

### Why Flutter
- Single codebase for iOS and Android
- Native performance with hot reload for rapid development
- Strong ecosystem for restaurant/food apps

### Why NestJS
- Enterprise-grade architecture with TypeScript
- Built-in support for microservices
- Excellent GraphQL integration

## Testing Strategy

Once components are implemented:
- **Mobile**: Widget tests, integration tests, golden tests for UI
- **Backend**: Unit tests with Jest, E2E tests for APIs
- **TypeDB**: Query validation tests, data integrity tests
- **LFM2-VL**: Model accuracy tests, inference performance tests