# MultaFacile

Android app for calculating Italian traffic fines (Codice della Strada), tracking payment deadlines and license points.

## Features

- Speeding fine calculator by road type and excess speed
- Calculator for common violations (parking, red light, phone use, ...)
- 30% early-payment discount and late-payment surcharge
- License points tracking with new-driver (neopatentato) rules
- Local history with deadline reminders
- Italian, English and Persian localisation

## Tech stack

- Kotlin, Jetpack Compose, Material 3
- Hilt, Room, DataStore
- Navigation Compose
- AlarmManager-based reminders

## Build

```bash
./gradlew assembleDebug
./gradlew testDebugUnitTest
```

Requires JDK 17 and Android SDK 35.

## Disclaimer

Fine amounts and point deductions are indicative and may not reflect the latest legislation. Always verify against the official ticket.
