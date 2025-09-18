# TasteConnect ECO-System

Ein intelligentes gastronomisches ECO-System, das Gäste und Restaurants durch KI-gestützte Personalisierung und TypeDB-basierte Wissensdatenbank verbindet.

## 🎯 Vision

TasteConnect revolutioniert das Restaurant-Erlebnis durch:
- Personalisierte Menüempfehlungen basierend auf individuellen Präferenzen
- Nahtlose Integration von Reservierung, Bestellung und Bezahlung
- Optimale Verbindung zwischen Gästen und Restaurants
- KI-gestützte Kommunikation zwischen Küche, Service und Gästen

## 🚀 Kernfunktionen

### Für Gäste
- **Smart Reservierung**: Tischreservierung mit Präferenzberücksichtigung
- **Personalisierte Empfehlungen**: KI-basierte Menüvorschläge unter Berücksichtigung von Allergien und Vorlieben
- **Integrierte Bezahlung**: TWINT, Kreditkarten, Mobile Payment
- **Entdeckung**: Neue Gerichte und Restaurants basierend auf persönlichem Geschmacksprofil

### Für Restaurants
- **Intelligente Auslastung**: Optimierte Tischbelegung durch KI
- **Küchen-Integration**: Direktanbindung an Kitchen Display Systeme
- **Gäste-Insights**: Datengetriebene Einblicke in Präferenzen
- **Upselling-Potenzial**: Automatische Zusatzempfehlungen

## 🛠 Technologie-Stack

- **Mobile Apps**: Flutter (iOS/Android)
- **Backend**: Node.js, NestJS, GraphQL
- **Wissensdatenbank**: TypeDB mit LFM2-VL Integration
- **Cloud**: Schweizer Datacenter
- **Payment**: TWINT, SIX Payment Services

## 📍 Zielmarkt

Primär: **Schweiz** (DE/FR/IT/EN)
- Zürich (Pilot-Launch)
- Expansion: Basel, Bern, Genf, Lausanne

## 📂 Projekt-Struktur

```
TasteConnect/
├── CLAUDE.md                    # AI Assistant Guidelines
├── MACHBARKEITSSTUDIE_TasteConnect.md  # Feasibility Study
├── README.md                    # This file
├── .gitignore                   # Git ignore rules
├── apps/                        # Applications (coming soon)
│   ├── mobile/                  # Flutter App
│   ├── restaurant-dashboard/    # Restaurant Management
│   └── kitchen-display/         # Kitchen System
├── backend/                     # Backend Services (coming soon)
│   ├── api-gateway/
│   ├── services/
│   └── typedb-schemas/
└── docs/                        # Documentation (coming soon)
```

## 🚦 Status

**Phase**: Projekt-Initialisierung
**Nächste Schritte**:
1. TypeDB Schema Design
2. Flutter App Setup
3. Backend API Grundgerüst
4. LFM2-VL Prototyp

## 📋 Anforderungen

### Entwicklung
- Flutter SDK 3.x
- Node.js 18+
- TypeDB 2.x
- Docker & Kubernetes

### Team
- Tech Lead / Architect
- Flutter Developer (2x)
- Backend Developer (2x)
- ML Engineer (LFM2-VL)
- TypeDB Specialist
- DevOps Engineer

## 🤝 Contributing

Das Projekt befindet sich in der Initialisierungsphase. Contribution Guidelines folgen.

## 📄 Lizenz

Proprietary - AALS Software AG

## 📞 Kontakt

**Projekt**: TasteConnect
**Organisation**: AALS Software AG / Locara
**Location**: Schweiz

---

*Weitere Details zur technischen Architektur und Implementierung finden Sie in der [Machbarkeitsstudie](MACHBARKEITSSTUDIE_TasteConnect.md).*