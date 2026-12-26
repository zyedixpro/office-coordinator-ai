# Architecture & Internal Design

This document details the core engineering decisions behind **Office Coordinator AI**.

## 1. Sub-MB Binary Media Chunking on Edge SQLite (`src/media-store.mjs`)

Self-hosting voice-first tools typically fails on operational complexity because developers must configure S3 buckets, IAM policies, CORS rules, and presigned URLs alongside a relational database.

To achieve **single-binding deployment** (requiring only one Cloudflare D1 database), `src/media-store.mjs` implements deterministic chunked binary storage:
- Client voice recorders encode speech using `audio/webm;codecs=opus` at `24 kbps` (`~3 KB/second`, meaning a 20-second executive voice note is only `~60 KB`).
- Base64 payloads are sliced into `350,000`-character segments (`~262 KB` raw binary), safely below Cloudflare D1's `1 MB` row/statement ceiling.
- Rows are written atomically via `db.batch(...)` keyed by `(media_id, chunk_idx)` and streamed back with `Cache-Control: public, max-age=86400` on `GET /api/media/:id`.

## 2. Idempotent Zero-Spam Deadline State Machine (`src/alerts-engine.mjs`)

Scheduled cron triggers (`*/5 * * * *`) and client `/api/bootstrap` polls can overlap concurrently across global edge PoPs. To guarantee **at-most-once** alert delivery per lifecycle stage without distributed locks:

1. Each row in `tasks_v3` persists a JSON stage ledger (`notified_stages`, initialized to `["emp_assigned"]`).
2. `computeDeadlineStageTransitions(taskRow, memberName, nowMs)` is a pure deterministic function:
   - `0 < minsLeft <= 15` and `"emp_near_15m"` absent → emits a single `EMPLOYEE`-targeted `near_deadline` alert.
   - `minsLeft <= 0` and `"boss_deadline_ask"` absent → emits a single `ROLE`-targeted (`BOSS1`, `BOSS2`, or `MAKER`) `boss_ask_permission` alert.
3. Alerts in `targeted_alerts` are strictly partitioned by `(target_type, target_role, target_member_id)`. `GET /api/bootstrap` filters alerts server-side so executives never receive cross-role noise or employee reminders.

## 3. Isolated `Queries` Engine (`queries_v3`)

In real-world team operations, questions like *"Should this Proforma Invoice include 18% GST?"* or *"Did the courier arrive?"* are **not tasks with deadlines**. Mixing clarifications into `tasks_v3` causes false overdue alerts.

Office Coordinator AI separates `queries_v3` at both the database and intent-router layers:
- Spoken commands containing clarification/doubt semantics route automatically to `intent = "ask_query"`.
- Dedicated two-way voice/text threads (`POST /api/queries`, `POST /api/queries/:id/reply`) notify only the specific recipient and sender upon reply.

## 4. Single-Binary Win32 WebView2 Desktop Packaging (`desktop-win32/`)

Distributing Electron apps (`~180 MB`) over chat tools is impractical for SMB teams, while raw `.bat` or browser shortcuts lack system-tray background daemons and local disk persistence.

`desktop-win32/build_desktop_suite.py` compiles 4 standalone `~1.17 MB` native Windows executables using the built-in Windows `.NET Framework 4.x` compiler (`csc.exe`):
- **Zero Loose DLLs:** `Microsoft.Web.WebView2.Core.dll`, `Microsoft.Web.WebView2.WinForms.dll`, and `WebView2Loader.dll` (`x64` & `x86`) are embedded as Win32 manifest resources and resolved prior to JIT compilation of `AppRunner` via `[MethodImpl(MethodImplOptions.NoInlining)]` and `AppDomain.CurrentDomain.AssemblyResolve`.
- **Automatic Local Offline Memory Vault:** Every background sync writes `1_Offline_Memory_Viewer.html`, `2_Tasks_Memory.csv` (UTF-8 BOM for Excel), `3_Conversations_And_Queries.txt`, `4_Full_Database_Backup.json`, and downloads new `.webm` voice recordings into `Office_Offline_Memory/<ROLE>/Voice_And_Files/`. If a PC boots without internet connectivity, `NavigationCompleted` automatically renders the local `1_Offline_Memory_Viewer.html`.
