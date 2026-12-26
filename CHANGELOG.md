# Changelog

All notable changes to **Office Coordinator AI** follow [Semantic Versioning](https://semver.org/).

## [3.4.0] - 2026-12-26

### Added
- **Automatic Local Offline PC Memory Vault (`Office_Offline_Memory/`):** Native Win32 WebView2 clients now continuously persist offline HTML dashboards, UTF-8 BOM Excel CSVs, conversation logs, and `.webm` voice caches with automatic offline fallback on `NavigationCompleted`.
- **Sub-80ms 1-Tap Fast Words:** Instant preset reply chips inside both employee alert modals and task/query cards bypassing LLM round-trips.
- **Isolated Two-Way `Queries` Channel (`queries_v3`):** Dedicated voice and text doubt/clarification threads decoupled from deadline task tracking.
- **Modular Core & Automated Unit Tests:** Extracted `time-ist.mjs`, `media-store.mjs`, `alerts-engine.mjs`, `ai-engine.mjs`, and `schema.mjs` with zero-dependency Node unit test suite and GitHub Actions CI.

## [3.0.0] - 2026-12-24

### Added
- **2-Way Original Opus Voice Notes & Attachments:** Sub-MB D1 chunked binary media storage (`media_chunks`) streaming executive voice instructions and attached files directly to the assigned team member.
- **Zero-Spam Idempotent Deadline Engine:** Eliminated repetitive executive notifications; added once-only `T-15m` assignee heads-up and hands-free deadline permission prompt.

## [2.0.0] - 2026-12-23

### Added
- **Single-Binary Native Windows WebView2 Suite:** 4 role-dedicated `.exe` clients (`Maker`, `Boss 1`, `Boss 2`, `Employee`) with procedural 3D Apple Liquid Glass multi-resolution `.ico` icons and system tray background sync.
- **Apple Liquid Glass UI & Natural Speech Synthesis:** Frosted refractive UI paired with natural human TTS voice synthesis.

## [1.0.0] - 2026-12-23

### Added
- Initial Cloudflare Workers + D1 SQLite edge task coordinator with `10:00–21:00` office-hours scheduled cron triggers.
