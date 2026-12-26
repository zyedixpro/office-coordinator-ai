# Security Policy

## Supported Versions

| Version | Supported |
| :--- | :---: |
| `3.4.x` | ✅ |
| `< 3.0` | ❌ |

## Security Architecture & Threat Model

1. **Server-Side Credential Isolation:**
   - LLM/TTS API keys are stored exclusively inside Cloudflare Worker Secrets (`env.GEMINI_API_KEY`) or the server-side `settings` table in Cloudflare D1.
   - `GET /api/bootstrap` returns only a boolean `has_gemini_key` and a masked fingerprint (`maskApiKey`: first 6 + last 4 chars). Raw keys are **never** transmitted to browser or desktop clients.
2. **Parameterized SQL Queries:**
   - Every D1 SQLite statement in `src/` uses prepared `.prepare(...).bind(...)` parameter binding — zero string-concatenated SQL.
3. **XSS & Output Sanitization:**
   - All user-supplied transcripts, task titles, query strings, and filenames rendered in both the web SPA (`esc(...)`) and the C# Offline HTML Viewer (`HtmlEsc(...)`) undergo strict HTML entity escaping.
   - Attachment filenames in `Content-Disposition` strip quote characters and enforce path-traversal-safe basename sanitization (`SanitizeFileName`) before local disk caching.
4. **Least-Privilege Desktop Client (`asInvoker`):**
   - Compiled Windows executables declare `requestedExecutionLevel level="asInvoker"` in their embedded Win32 application manifest, do **not** modify Windows Registry autorun keys, and embed unmodified Microsoft-signed WebView2 loader binaries.

## Reporting a Vulnerability

Please **do not** open a public GitHub issue for sensitive security vulnerabilities. Instead:
1. Use GitHub's **Report a vulnerability** button under the repository's **Security → Advisories** tab (`https://github.com/zyedixpro/office-coordinator-ai/security/advisories/new`).
2. Include reproduction steps, affected endpoint/component, and potential impact.

We aim to acknowledge all security reports within **48 hours** and ship a patched release within **7 days**.
