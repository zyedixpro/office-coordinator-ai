# Contributing to Office Coordinator AI

Thank you for helping improve **Office Coordinator AI**! We welcome bug fixes, model provider adapters, accessibility improvements, and cross-platform desktop tooling.

## Development Workflow

1. **Fork & Clone** the repository:
   ```bash
   git clone https://github.com/<your-username>/office-coordinator-ai.git
   cd office-coordinator-ai
   npm install
   ```
2. **Create a Feature Branch:**
   ```bash
   git checkout -b feat/your-feature-name
   ```
3. **Regenerate UI Bundle (if modifying `scripts/generate_ui_bundle.py`):**
   ```bash
   npm run generate:ui
   ```
4. **Verify Syntax & Unit Tests:**
   ```bash
   npm run check:syntax
   npm test
   ```
5. **Security Hygiene Before Committing:**
   - Never commit `cloudflare.config.ts` with real database UUIDs, `.env` files, API keys, or personal deployment URLs. Always keep `cloudflare.config.example.ts` generic.

## Pull Request Checklist

- [ ] `npm run check:syntax` and `npm test` pass locally on Node `>= 22`.
- [ ] New logic in `src/` includes unit tests in `tests/`.
- [ ] No hardcoded secrets, account IDs, or personal endpoints exist in the diff.
- [ ] Documentation (`README.md` / `ARCHITECTURE.md`) is updated if public APIs or schemas changed.

## Code of Conduct

All contributors are expected to follow our [Code of Conduct](./CODE_OF_CONDUCT.md).
