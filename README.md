# Office Coordinator AI

[![CI](https://github.com/zyedixpro/office-coordinator-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/zyedixpro/office-coordinator-ai/actions/workflows/ci.yml)
[![Security Audit](https://github.com/zyedixpro/office-coordinator-ai/actions/workflows/security.yml/badge.svg)](https://github.com/zyedixpro/office-coordinator-ai/actions/workflows/security.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-4F46E5.svg)](./LICENSE)
[![Runtime: Cloudflare Workers + D1](https://img.shields.io/badge/Edge-Cloudflare_Workers_%2B_D1-F38020.svg)](./ARCHITECTURE.md)
[![Desktop: Native Win32 WebView2](https://img.shields.io/badge/Desktop-Win32_WebView2_Single_EXE-0EA5E9.svg)](./desktop-win32/)

**Office Coordinator AI** is an open-source, self-hostable, **voice-first multi-role task & query orchestration platform** built for high-velocity teams, operations desks, studios, and SMBs.

Unlike heavyweight ticket trackers that flood executives and contributors with repetitive notification spam, Office Coordinator AI acts as a **calm, zero-spam live voice coordinator**: executives assign work naturally by voice note (with optional PDF/spreadsheet/printout attachments), the multimodal AI router extracts the spoken assignee, task title, and deadline, and delivers the **original recorded executive voice note** exclusively to that team member — while maintaining an automatic **offline local memory vault** on every desktop client.

<p align="center">
  <img src="./docs/assets/desktop-icons-suite.png" alt="Office Coordinator AI 4-Role Native Desktop Suite" width="760" />
</p>

---

## Why Office Coordinator AI Exists

Small-to-midsize operations teams and creative/engineering studios routinely coordinate through unstructured voice notes and chat groups, leading to three systemic failures:
1. **Notification Fatigue:** Group channels ping every executive and teammate on every intermediate message.
2. **Lost Context:** Text-only trackers strip the nuance and urgency of an executive's original spoken instructions or attached printouts.
3. **Cloud-Only Fragility:** Pure SaaS tools become inaccessible during ISP outages and leave teams without local audit records.

Office Coordinator AI solves all three on a **$0/month serverless edge footprint** (Cloudflare Workers + D1 SQLite) paired with **1.1 MB standalone Windows WebView2 `.exe` clients** that continuously mirror tasks, voice recordings, and CSV/HTML reports to local disk.

---

## System Architecture

```mermaid
flowchart LR
    subgraph Clients["Multi-Role Clients (Web + Single-Binary Win32 WebView2 EXEs)"]
        M["1. Coordinator / Maker Studio"]
        B1["2. Executive 1 Dashboard"]
        B2["3. Executive 2 Dashboard"]
        E["4. Team Member Inbox"]
    end

    subgraph Edge["Cloudflare Edge Worker + Scheduled Cron (*/5 * * * *)"]
        R["HTTP Router & Role-Scoped Bootstrap"]
        AI["Multimodal Intent & Phonetic Roster Matcher"]
        TTS["Natural Speech Synthesizer (Verbatim Sanitizer)"]
        SM["Idempotent Zero-Spam Deadline State Machine"]
    end

    subgraph Storage["Cloudflare D1 Edge SQLite"]
        T[("tasks_v3 & queries_v3")]
        MC[("media_chunks (350 KB Base64 Chunks)")]
        AL[("targeted_alerts & conversations_v3")]
    end

    subgraph Vault["Local PC Offline Memory Vault (Per Client)"]
        V["Offline HTML Viewer + Excel CSV + Cached .webm Voice Notes"]
    end

    M & B1 & B2 <-->|"24kbps Opus Voice + Attachments"| R
    E <-->|"1-Tap Fast Words + Voice Replies"| R
    R --> AI & TTS & SM
    AI & SM <--> T & MC & AL
    Clients -->|"Auto-Sync Background Daemon"| V
```

---

## Key Engineering Highlights

| Capability | Architecture Detail |
| :--- | :--- |
| **2-Way Original Voice Notes + Multimodal Extraction** | Records compact `24 kbps` Opus `.webm` voice notes, extracts structured JSON (`intent`, `assignee_name`, `task_title`, `deadline_ist`) in `~1.7s`, and routes the playable raw audio recording to the exact addressee. |
| **Zero-Spam Idempotent Alert State Machine** | Executives receive **zero** intermediate nag alerts. Assignees receive 1 assignment alert + 1 gentle heads-up at `T-15m` (`emp_near_15m`). At deadline (`T-0`), the assigning executive is asked **once** (`boss_deadline_ask`) via hands-free voice whether to ping the assignee. |
| **Isolated Two-Way `Queries` Channel** | Clarifications and doubts (Executive ⇄ Employee) are stored in `queries_v3` rather than `tasks_v3`, preventing ad-hoc questions from polluting deadline metrics or triggering overdue cron checks. |
| **`< 80ms` 1-Tap Fast Words** | Preset micro-responses (*"Okay, understood"*, *"Sending shortly"*, *"In 10 mins"*, *"Completed"*) bypass LLM inference on the edge worker for sub-80ms acknowledgments and automatic `+10m` ETA recalculation. |
| **Sub-MB D1 Binary Chunking (`media_chunks`)** | Splits voice notes and PDF/spreadsheet attachments (up to `4.5 MB`) into `350 KB` base64 rows inside Cloudflare D1 — eliminating external object-storage dependencies for self-hosters. |
| **Single-Binary Win32 WebView2 Desktop Suite + Offline Vault** | Compiles 4 standalone `.exe` apps (`~1.17 MB` each, `0` external DLLs via CLR `AssemblyResolve`, `asInvoker` manifest) that continuously export offline HTML viewers, UTF-8 BOM Excel CSVs, conversation journals, and `.webm` audio caches into `Office_Offline_Memory/`. |

---

## Repository Structure

```text
office-coordinator-ai/
├── src/
│   ├── index.mjs           # Cloudflare Worker fetch & scheduled cron entrypoint
│   ├── schema.mjs          # Self-healing D1 SQLite migrations & settings masking
│   ├── ai-engine.mjs       # Multimodal voice-to-intent & verbatim TTS adapter
│   ├── alerts-engine.mjs   # Phonetic roster matching & idempotent deadline state machine
│   ├── media-store.mjs     # 350 KB chunked D1 binary media splitter & stream loader
│   ├── time-ist.mjs        # Timezone-aware office hours & friendly deadline math
│   └── ui.mjs              # Generated multi-role Apple Liquid Glass SPA bundle
├── desktop-win32/
│   └── build_desktop_suite.py  # Standalone C#/.NET WebView2 4-EXE compiler & procedural .ico renderer
├── scripts/
│   ├── generate_ui_bundle.py   # Compiles multi-role UI bundle & portable HTML launchers
│   └── check-syntax.mjs        # Zero-dependency ES module syntax verifier
├── tests/
│   └── office-coordinator.test.mjs  # Node native unit test suite
├── ARCHITECTURE.md
├── SECURITY.md
├── CONTRIBUTING.md
└── CHANGELOG.md
```

---

## Quickstart (Self-Hosting in 3 Minutes)

### Prerequisites
- **Node.js** `>= 22.0.0`
- **Python** `>= 3.10` (optional, for regenerating UI bundles or compiling Windows `.exe` clients)
- A free **Cloudflare** account & a **Gemini API Key**

### 1. Clone, Install & Run Unit Tests
```bash
git clone https://github.com/zyedixpro/office-coordinator-ai.git
cd office-coordinator-ai
npm install
npm test
```

### 2. Provision Cloudflare D1 & Deploy Edge Worker
```bash
npx cf auth login
npx cf d1 create office-coordinator-db
```
Copy `cloudflare.config.example.ts` to `cloudflare.config.ts`, paste your new D1 database `id`, and deploy:
```bash
npx cf deploy
```
Open your deployed URL (`/` for Maker/Coordinator, `/boss1` for Executive 1, `/boss2` for Executive 2, `/team` for Team Member Inbox) and paste your API key once in **Team & Voice → Save Key** (stored server-side in D1, never exposed to client bundles).

### 3. (Optional) Compile the 4 Standalone Windows `.EXE` Clients
On any Windows 10/11 machine (uses built-in `.NET Framework 4.x` `csc.exe` and automatically fetches the official `Microsoft.Web.WebView2` NuGet SDK):
```bash
pip install pillow
OFFICE_COORDINATOR_URL="https://your-deployment.pages.dev" npm run build:desktop
```
Outputs 4 single-file `.exe` applications and shareable `.zip` archives into `dist/windows-exe/`.

---

## REST API Overview

| Method & Endpoint | Purpose |
| :--- | :--- |
| `GET /api/health` | Edge service health & semantic version check |
| `GET /api/bootstrap?role=MAKER\|BOSS1\|BOSS2\|EMPLOYEE&member_id=<id>` | Returns role-scoped active alerts, tasks, separate queries, roster, and conversation log |
| `POST /api/assistant` | Multimodal voice/text executive command router (`assign_task`, `ask_query`, `ping_employee`, `update_task`, `status_query`) |
| `POST /api/tasks/:id/employee-reply` | Submits employee voice note, edited attachment, or `<80ms` 1-tap `fast_reply` |
| `POST /api/tasks/:id/ping` | Sends targeted live status check-in to a specific assignee |
| `POST /api/queries` & `POST /api/queries/:id/reply` | Separate 2-way voice/text query & doubt resolution threads |
| `GET /api/media/:mediaId` | Reassembles and streams chunked Opus audio or file attachments from D1 |

---

## Roadmap

- [ ] **Pluggable Model Providers:** Native adapters for OpenAI Realtime / Whisper / GPT-4o-mini alongside Gemini Interactions API (#1)
- [ ] **Cross-Platform Desktop Parity:** Tauri v2 macOS & Linux menu-bar clients with Offline Vault parity (#2)
- [ ] **Cloudflare R2 Large-Attachment Tier:** Automatic tiering to R2 for `> 10 MB` CAD/video deliverables while keeping `< 4.5 MB` zero-config D1 chunking (#3)
- [ ] **Webhook & Messaging Bridges:** Outbound signed webhooks for Slack & WhatsApp Cloud API (#4)

---

## Contributing & Security

Contributions, bug reports, and architecture proposals are welcome! Please read [CONTRIBUTING.md](./CONTRIBUTING.md) before opening a pull request and review [SECURITY.md](./SECURITY.md) for responsible vulnerability disclosure.

## License

Released under the [MIT License](./LICENSE). Maintained by [@zyedixpro](https://github.com/zyedixpro).
