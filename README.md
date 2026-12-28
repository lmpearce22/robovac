# Eufy RobovVac control for Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg?style=for-the-badge)](https://github.com/custom-components/hacs)
[![Sponsor me on Github Sponsors](https://img.shields.io/badge/Sponsor-ea4aaa?style=for-the-badge&logo=github-sponsors&logoColor=%23EA4AAA&labelColor=white)](https://github.com/sponsors/damacus)

A Eufy RoboVac integration for Home Assistant.

📖 **[Full Documentation](https://damacus.github.io/robovac)**

## ⚠️ Breaking Change in v2.0.0

**Version 2.0.0 requires you to remove and re-add the integration.** See the [upgrade guide](https://damacus.github.io/robovac) for details.

## Installation

See the [installation guide](https://damacus.github.io/robovac) for full instructions.

## Debugging

See the [troubleshooting guide](https://damacus.github.io/robovac) for debugging instructions.

## L60 Hybrid SES (T2278)

This fork exposes local cleaning and mode controls for the Eufy L60 Hybrid SES (`T2278`):

- Clean type, mop water level, fan speed, and edge mopping
- BoostIQ and Do Not Disturb
- Room cleaning from the Room select or Home Assistant clean-area segments
- Self-Empty Station buttons for **Empty dust bin** and **Cut hair**
- Status, last-clean, consumable, firmware, and Wi-Fi sensors

Room cleaning needs the map ID and room IDs from the vacuum. In **Settings → Devices & services → Eufy Robovac → Configure**, set **Room segment map ID** (usually `1`) and **Room segments** as comma-separated `id:name` pairs, for example `1:Kitchen,2:Living Room`. Those rooms then appear in the Room select and as native clean-area segments.

Scheduling and other app-only settings can stay in the Eufy app. All control remains local over Tuya.

## Model Validation

Validate if your RoboVac model is supported:

```bash
python -m custom_components.robovac.model_validator_cli --list
```

## Development

See [DEVELOPMENT.md](DEVELOPMENT.md) for contribution guidelines and development setup.
