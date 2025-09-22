# TasteConnect Mobile App

Flutter mobile application for TasteConnect ecosystem.

## Setup

1. Install Flutter SDK 3.x
2. Run `flutter create . --org ch.tasteconnect --project-name tasteconnect_mobile`
3. Run `flutter pub get` to install dependencies

## Architecture

- **Framework**: Flutter 3.x
- **State Management**: Riverpod 2.x
- **Navigation**: Go Router
- **HTTP Client**: Dio
- **Dependency Injection**: GetIt

## Key Features

- Guest reservation system
- Personalized menu recommendations
- Integrated payment (TWINT, Credit Cards)
- Multi-language support (DE/FR/IT/EN)
- Real-time order tracking

## Development

```bash
flutter run                  # Run in development
flutter test                 # Run tests
flutter analyze             # Static analysis
flutter build apk          # Build Android
flutter build ios          # Build iOS
```