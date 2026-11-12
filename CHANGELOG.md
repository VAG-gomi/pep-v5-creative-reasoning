# Changelog

## 1.0.0

- Added stable `compile_concept` Python API and `pep-compile` CLI.
- Added JSON contract schema, Muse instructions, architecture documentation, tests, and CI.
- Normalized recovered PEP-v5 prototype modules into importable package modules.
- Added provider-neutral `ImageProvider`, `ImageRequest`, `ImageResult`, and `create_image()` interfaces.
- Added local append-only `WitnessStore` with SHA-256 hash-chain verification.
- Added boundary, Unicode, CLI-error, provider, and tamper-detection regression tests.
- Added `ProviderCapabilities` negotiation so different AI hosts can advertise and receive compatible image requests.
