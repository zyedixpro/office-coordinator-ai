import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORTABLE_DIR = ROOT / "portable-clients"
CF_SRC = ROOT / "src"
PORTABLE_DIR.mkdir(parents=True, exist_ok=True)
CF_SRC.mkdir(parents=True, exist_ok=True)

# Defaults to same-origin ("") for self-hosted Cloudflare Workers/Pages; set OFFICE_COORDINATOR_URL for offline HTML launchers.
API_BASE = os.environ.get("OFFICE_COORDINATOR_URL", "").rstrip("/")

LIQUID_CSS = r"""
:root {
  --glass: linear-gradient(135deg, rgba(255, 255, 255, 0.78) 0%, rgba(255, 255, 255, 0.52) 100%);
  --glass-strong: linear-gradient(135deg, rgba(255, 255, 255, 0.93) 0%, rgba(255, 255, 255, 0.78) 100%);
  --border: rgba(255, 255, 255, 0.88);
  --shadow: 0 18px 46px -12px rgba(15, 23, 42, 0.09), 0 2px 8px rgba(15, 23, 42, 0.03), inset 0 1.5px 1px rgba(255, 255, 255, 0.96);
  --text: #0f172a;
  --muted: #55637a;
  --accent: #4f46e5;
  --green: #16a34a;
  --danger: #e11d48;
  --spring: cubic-bezier(0.22, 1, 0.36, 1);
}
* { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }
body {
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Inter", "Segoe UI", system-ui, sans-serif;
  color: var(--text);
  background: #eef3fb;
  min-height: 100vh;
  overflow-x: hidden;
  padding-bottom: 54px;
  line-height: 1.48;
}
.aurora {
  position: fixed; inset: 0; z-index: -1; overflow: hidden;
  background: radial-gradient(circle at 50% 0%, #f7faff 0%, #e9f0fc 60%, #eef2ff 100%);
}
.orb { position: absolute; border-radius: 50%; filter: blur(80px); opacity: 0.40; animation: floatOrb 22s ease-in-out infinite alternate; }
.orb.a { width: 420px; height: 420px; background: #818cf8; top: -120px; left: -80px; }
.orb.b { width: 400px; height: 400px; background: #38bdf8; top: 15%; right: -100px; animation-duration: 26s; }
.orb.c { width: 350px; height: 350px; background: #e879f9; bottom: -100px; left: 22%; animation-duration: 28s; }
@keyframes floatOrb {
  0% { transform: translate3d(0, 0, 0) scale(1); }
  100% { transform: translate3d(28px, -24px, 0) scale(1.06); }
}
.glass {
  background: var(--glass);
  backdrop-filter: blur(32px) saturate(185%);
  -webkit-backdrop-filter: blur(32px) saturate(185%);
  border: 1px solid var(--border);
  box-shadow: var(--shadow);
  border-radius: 26px;
}
.shell { max-width: 720px; margin: 0 auto; padding: 16px 15px 0; }
.topbar {
  display: flex; align-items: center; justify-content: space-between; gap: 10px;
  padding: 10px 16px; border-radius: 999px; margin-bottom: 16px; flex-wrap: wrap;
}
.brand { display: flex; align-items: center; gap: 10px; }
.logo-dot {
  width: 36px; height: 36px; border-radius: 50%;
  background: linear-gradient(135deg, #4f46e5, #06b6d4, #ec4899);
  display: flex; align-items: center; justify-content: center; color: #fff; font-size: 16px; font-weight: 800;
  box-shadow: 0 6px 14px rgba(79, 70, 229, 0.28), inset 0 1px 2px rgba(255,255,255,0.8);
}
.b-title { font-size: 15px; font-weight: 700; letter-spacing: -0.02em; }
.b-sub { font-size: 11.5px; color: var(--muted); }
.seg { display: inline-flex; background: rgba(15, 23, 42, 0.06); padding: 3.5px; border-radius: 999px; gap: 3px; }
.seg button {
  border: none; background: transparent; padding: 6px 14px; border-radius: 999px;
  font-size: 12.5px; font-weight: 600; color: var(--muted); cursor: pointer; transition: all 0.25s var(--spring);
}
.seg button.active { background: #fff; color: var(--text); box-shadow: 0 3px 10px rgba(15,23,42,0.08); }

/* LIVE VOICE ASSISTANT CARD */
.assistant-box { padding: 24px 20px; text-align: center; margin-bottom: 16px; }
.orb-holder { position: relative; width: 88px; height: 88px; margin: 0 auto 12px; display: flex; align-items: center; justify-content: center; }
.orb-halo {
  position: absolute; inset: -6px; border-radius: 50%;
  background: conic-gradient(from 0deg, #4f46e5, #06b6d4, #ec4899, #8b5cf6, #4f46e5);
  opacity: 0.20; filter: blur(10px); transition: all 0.3s var(--spring);
}
.mic-orb {
  position: relative; width: 78px; height: 78px; border-radius: 50%;
  border: 2px solid rgba(255, 255, 255, 0.92);
  background: linear-gradient(135deg, #4f46e5, #06b6d4, #ec4899);
  color: #fff; font-size: 30px; cursor: pointer;
  box-shadow: 0 14px 30px rgba(79, 70, 229, 0.32), inset 0 2px 4px rgba(255,255,255,0.75);
  transition: transform 0.25s var(--spring); display: flex; align-items: center; justify-content: center;
}
.mic-orb:hover { transform: scale(1.05); }
.mic-orb:active { transform: scale(0.94); }
.orb-holder.recording .orb-halo { inset: -16px; opacity: 0.80; background: conic-gradient(from 0deg, #e11d48, #fb7185, #f43f5e, #e11d48); animation: spin 1.3s linear infinite; }
.orb-holder.recording .mic-orb { background: linear-gradient(135deg, #e11d48, #f43f5e); }
.orb-holder.speaking .orb-halo { inset: -14px; opacity: 0.72; background: conic-gradient(from 0deg, #10b981, #06b6d4, #4f46e5, #10b981); animation: spin 2s linear infinite; }
@keyframes spin { 0% { transform: rotate(0deg) scale(0.96); } 50% { transform: rotate(180deg) scale(1.07); } 100% { transform: rotate(360deg) scale(0.96); } }

.a-title { font-size: 17.5px; font-weight: 700; letter-spacing: -0.02em; }
.a-sub { font-size: 12.5px; color: var(--muted); margin-top: 4px; }

.attach-row { margin-top: 12px; display: flex; justify-content: center; align-items: center; gap: 8px; flex-wrap: wrap; }
.input-pill {
  margin-top: 12px; display: flex; align-items: center; gap: 8px;
  background: rgba(255, 255, 255, 0.82); border: 1px solid #fff;
  padding: 6px 6px 6px 15px; border-radius: 999px;
}
.input-pill input { flex: 1; border: none; background: transparent; font-size: 13.5px; color: var(--text); outline: none; }

.reply-card {
  margin-top: 14px; padding: 13px 16px; border-radius: 18px;
  background: rgba(255, 255, 255, 0.84); border: 1px solid #fff;
  text-align: left; font-size: 13.5px; white-space: pre-line;
  animation: fadeUp 0.28s var(--spring);
}
@keyframes fadeUp { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: translateY(0); } }

/* BUTTONS */
.btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 6px;
  padding: 8px 15px; border-radius: 999px; border: 1px solid rgba(255,255,255,0.9);
  background: rgba(255, 255, 255, 0.80); color: var(--text); font-size: 12.5px; font-weight: 600;
  cursor: pointer; box-shadow: 0 3px 10px rgba(15,23,42,0.05); transition: all 0.22s var(--spring); text-decoration: none;
}
.btn:hover { background: #fff; transform: translateY(-1px); }
.btn:active { transform: scale(0.95); }
.btn-primary { background: linear-gradient(135deg, #4f46e5, #6366f1); color: #fff; border-color: transparent; box-shadow: 0 6px 16px rgba(79,70,229,0.25); }
.btn-green { background: linear-gradient(135deg, #16a34a, #22c55e); color: #fff; border-color: transparent; box-shadow: 0 6px 16px rgba(22,163,74,0.24); }
.btn-voice { background: linear-gradient(135deg, #0ea5e9, #4f46e5); color: #fff; border-color: transparent; }
.btn-rec-active { background: linear-gradient(135deg, #e11d48, #f43f5e) !important; color: #fff !important; animation: pulseBtn 1.1s infinite; }
@keyframes pulseBtn { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.04); } }

/* TASK CARDS */
.stack { display: flex; flex-direction: column; gap: 12px; }
.task-card { padding: 18px 20px; border-radius: 24px; animation: fadeUp 0.28s var(--spring); }
.task-card.done { opacity: 0.65; }
.tc-top { display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; }
.who-tag { display: inline-flex; align-items: center; gap: 7px; font-size: 12.5px; font-weight: 700; color: var(--muted); margin-bottom: 4px; }
.av { width: 23px; height: 23px; border-radius: 50%; color: #fff; font-size: 11px; font-weight: 800; display: inline-flex; align-items: center; justify-content: center; }
.tc-title { font-size: 16px; font-weight: 700; letter-spacing: -0.01em; }
.task-card.done .tc-title { text-decoration: line-through; }
.dl-badge { padding: 5px 11px; border-radius: 999px; font-size: 11.5px; font-weight: 700; background: rgba(79,70,229,0.10); color: var(--accent); white-space: nowrap; }
.dl-badge.late { background: rgba(225,29,72,0.12); color: var(--danger); }

.voice-strip {
  margin-top: 11px; padding: 10px 13px; border-radius: 16px;
  background: rgba(255, 255, 255, 0.68); border: 1px solid rgba(255,255,255,0.9);
  display: flex; flex-direction: column; gap: 8px;
}
.vs-row { display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; font-size: 13px; }
.tc-foot { margin-top: 12px; display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; }

/* CALM LIVE ASSISTANT CHECK-IN MODAL */
.overlay { position: fixed; inset: 0; z-index: 100; background: rgba(15,23,42,0.26); backdrop-filter: blur(12px); display: flex; align-items: center; justify-content: center; padding: 16px; }
.modal-card { width: 100%; max-width: 450px; background: var(--glass-strong); backdrop-filter: blur(36px); border: 1.5px solid #fff; border-radius: 28px; padding: 24px; text-align: center; box-shadow: 0 28px 65px rgba(15,23,42,0.20); animation: fadeUp 0.28s var(--spring); }

.pills { display: flex; flex-wrap: wrap; gap: 7px; }
.name-pill { padding: 8px 16px; border-radius: 999px; border: 1px solid #fff; background: rgba(255,255,255,0.72); font-size: 13px; font-weight: 700; cursor: pointer; transition: all 0.2s var(--spring); }
.name-pill.active { background: var(--accent); color: #fff; border-color: var(--accent); box-shadow: 0 6px 15px rgba(79,70,229,0.28); }

.fast-words-wrap { display: flex; flex-wrap: wrap; gap: 6px; justify-content: center; margin-bottom: 14px; }
.fast-chip {
  padding: 6.5px 12.5px; border-radius: 999px;
  border: 1px solid rgba(79, 70, 229, 0.22);
  background: linear-gradient(135deg, rgba(255,255,255,0.92), rgba(238,242,255,0.86));
  color: #1e1b4b; font-size: 12px; font-weight: 700; cursor: pointer;
  box-shadow: 0 2px 8px rgba(79,70,229,0.08);
  transition: all 0.18s var(--spring);
}
.fast-chip:hover {
  background: linear-gradient(135deg, #4f46e5, #6366f1);
  color: #fff; border-color: transparent; transform: translateY(-1px) scale(1.02);
  box-shadow: 0 6px 14px rgba(79,70,229,0.24);
}
.fast-chip:active { transform: scale(0.95); }
.fast-chip.done-chip { border-color: rgba(22,163,74,0.28); background: linear-gradient(135deg, rgba(255,255,255,0.92), rgba(220,252,231,0.85)); color: #14532d; }
.fast-chip.done-chip:hover { background: linear-gradient(135deg, #16a34a, #22c55e); color: #fff; }

.g-input { width: 100%; padding: 10px 14px; border-radius: 14px; border: 1px solid #fff; background: rgba(255,255,255,0.82); font-size: 13.5px; outline: none; }
.toast { position: fixed; bottom: 20px; left: 50%; transform: translateX(-50%); z-index: 150; padding: 10px 18px; border-radius: 999px; background: rgba(15,23,42,0.88); color: #fff; font-size: 13px; font-weight: 600; }
.hidden { display: none !important; }
"""


def build_boss_or_maker_html(role_key: str, role_label: str, is_maker: bool = False) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{role_label} — Live Office Assistant</title>
  <style>{LIQUID_CSS}</style>
</head>
<body>
  <div class="aurora"><div class="orb a"></div><div class="orb b"></div><div class="orb c"></div></div>

  <div class="shell">
    <header class="glass topbar">
      <div class="brand">
        <div class="logo-dot">{"✦" if is_maker else "👔"}</div>
        <div>
          <div class="b-title">{role_label} — Live Assistant</div>
          <div class="b-sub" id="clk">10 AM – 9 PM • Live Cloud</div>
        </div>
      </div>

      <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
        <div class="seg">
          <button class="active" id="tabWork" onclick="showTab('work')">🎙️ Kaam (<span id="topTaskCnt">0</span>)</button>
          <button id="tabQueries" onclick="showTab('queries')">💬 Queries (<span id="topQueryCnt">0</span>)</button>
          {"<button id='tabTeam' onclick='showTab(\"team\")'>👥 Team & Voice</button>" if is_maker else ""}
        </div>
        <button type="button" class="btn" style="padding:6px 11px;font-size:11.5px;" onclick="openOfflineMemory()" title="PC mein saved Offline Memory Folder kholein">💾 Local Memory</button>
      </div>
    </header>

    <section id="secWork">
      <!-- ONE CALM LIVE VOICE ASSISTANT -->
      <div class="glass assistant-box">
        <div id="orbWrap" class="orb-holder">
          <div class="orb-halo"></div>
          <button id="btnMainMic" type="button" class="mic-orb" title="Tap karke bolein">🎙️</button>
        </div>
        <div class="a-title" id="micTitle">Tap Karein Aur Bol Ke Kaam Dein ya Poochein</div>
        <div class="a-sub" id="micHint">
          "Rahul ko bolo yeh Proforma Invoice bana ke print de 4 baje tak" • "Kartik se poocho kitna hua"
        </div>

        <!-- OPTIONAL FILE / PRINTOUT ATTACHMENT -->
        <div class="attach-row">
          <label class="btn" style="cursor:pointer;">
            📎 File / Printout Jodein (Optional)
            <input id="bossFileInp" type="file" class="hidden" />
          </label>
          <span id="attachedBadge" class="dl-badge hidden"></span>
        </div>

        <div class="input-pill">
          <input id="txtCmd" type="text" placeholder="Ya yahan likh kar Enter dabayein..." autocomplete="off" />
          <button id="btnTxtSend" type="button" class="btn btn-primary">Send ↑</button>
        </div>

        <div id="replyBox" class="reply-card hidden"></div>
      </div>

      <!-- SIMPLE FILTER -->
      <div style="display:flex;justify-content:space-between;align-items:center;margin:4px 4px 12px;">
        <div class="seg">
          <button class="active" id="fltActive" onclick="setFlt('active')">Chal Rahe Kaam (<span id="cAct">0</span>)</button>
          <button id="fltDone" onclick="setFlt('done')">Completed (<span id="cDone">0</span>)</button>
        </div>
      </div>

      <div id="taskStack" class="stack"></div>
    </section>

    <!-- SEPARATE QUERIES / DOUBTS TAB (DOES NOT MIX WITH TASKS!) -->
    <section id="secQueries" class="hidden">
      <div class="glass" style="padding:20px;margin-bottom:16px;">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:8px;">
          <h3 style="font-size:16.5px;">💬 Query / Sawal Poochein</h3>
          <span class="dl-badge">Task Se Alag Data</span>
        </div>
        <p style="font-size:12.5px;color:var(--muted);margin-bottom:12px;">
          Kisi se koi doubt ya sawal poochna ho jo Task list mein add na ho — neeche naam chunein aur bol ke ya likh ke bhejein:
        </p>
        <div id="qTargetPills" class="pills" style="margin-bottom:12px;"></div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;">
          <button id="btnBossQueryMic" type="button" class="btn btn-voice" style="padding:10px 16px;">
            🎙️ Bol Ke Query Bhejein
          </button>
          <div class="input-pill" style="margin-top:0;flex:1;min-width:210px;">
            <input id="inpBossQueryTxt" type="text" placeholder="Ya yahan apni query/sawal likhein..." autocomplete="off" />
            <button id="btnBossQuerySend" type="button" class="btn btn-primary">Send 💬</button>
          </div>
        </div>
      </div>

      <div id="queryStack" class="stack"></div>
    </section>

    <!-- MAKER TEAM & VOICE SETTINGS TAB -->
    <section id="secTeam" class="hidden">
      <div class="glass" style="padding:20px;margin-bottom:14px;">
        <h3 style="font-size:16px;margin-bottom:10px;">👥 Office Employees (Jinka Naam Leke Kaam Dena Hai)</h3>
        <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px;">
          <input id="newEmpName" type="text" class="g-input" style="flex:1;min-width:160px;" placeholder="Naam (e.g. Kartik, Rahul, Amit)" />
          <button id="btnAddEmp" type="button" class="btn btn-primary">+ Add</button>
        </div>
        <div id="empList" style="display:flex;flex-direction:column;gap:7px;"></div>
      </div>

      <div class="glass" style="padding:20px;">
        <h3 style="font-size:16px;margin-bottom:10px;">🔊 Assistant Human Voice & Gemini Key</h3>
        <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px;">
          <select id="voiceSel" class="g-input" style="flex:1;">
            <option value="Sulafat">👩 Sulafat — Warm Natural Female</option>
            <option value="Aoede">👩 Aoede — Soft Polite Female</option>
            <option value="Kore">👩 Kore — Clear Professional Female</option>
            <option value="Puck">👨 Puck — Natural Male</option>
            <option value="Charon">👨 Charon — Calm Executive Male</option>
          </select>
          <button id="btnVoiceTest" type="button" class="btn btn-primary">🔊 Test Voice</button>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <input id="keyInp" type="password" class="g-input" style="flex:1;" placeholder="Update Gemini API Key (Already Connected)" />
          <button id="btnKeySave" type="button" class="btn">Save Key</button>
        </div>
      </div>
    </section>
  </div>

  <!-- CALM DEADLINE LIVE ASSISTANT SHEET (FIRES ONLY ONCE AT DEADLINE!) -->
  <div id="assistantModal" class="overlay hidden">
    <div class="modal-card">
      <div class="orb-holder speaking" id="modalOrb" style="width:66px;height:66px;margin-bottom:10px;">
        <div class="orb-halo"></div>
        <div class="mic-orb" style="width:58px;height:58px;font-size:22px;">🤖</div>
      </div>
      <h3 style="font-size:17.5px;margin-bottom:6px;" id="mHead">Deadline Check-In</h3>
      <p style="font-size:13.5px;color:var(--muted);margin-bottom:16px;" id="mSub"></p>
      <div id="mVoicePlayWrap" class="hidden" style="margin-bottom:14px;"></div>
      <div style="display:flex;gap:8px;justify-content:center;flex-wrap:wrap;" id="mActions"></div>
    </div>
  </div>

  <audio id="audioPlayer" class="hidden"></audio>
  <div id="toastEl" class="toast hidden"></div>

  <script>
    const API_BASE = "{API_BASE}";
    const MY_ROLE_KEY = "{role_key}";
    const MY_LABEL = "{role_label}";

    let members = [], tasks = [], queries = [], settings = {{}}, flt = "active";
    let seenAlerts = new Set(), activeModalAlert = null;
    let attachedFile = null; // {{ name, mime, b64 }}
    let rec = null, recChunks = [], isRec = false;
    let qTarget = {{ type: "EMPLOYEE", id: 0, role: "", label: "Auto (Voice se)" }};
    let qRec = null, qRecChunks = [], qReplyRecId = 0;

    function toast(m) {{
      const e = document.getElementById("toastEl");
      e.textContent = m; e.classList.remove("hidden");
      setTimeout(() => e.classList.add("hidden"), 3200);
    }}
    function esc(s) {{ return String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); }}

    async function api(path, method = "GET", body = null) {{
      const opts = {{ method, headers: {{ "Content-Type": "application/json" }} }};
      if (body) opts.body = JSON.stringify(body);
      const r = await fetch(API_BASE + path, opts);
      const d = await r.json();
      if (!r.ok) throw new Error(d.error || "Error");
      return d;
    }}

    let currentPlayingBtn = null;
    function resetPlayBtn() {{
      if (currentPlayingBtn) {{
        currentPlayingBtn.textContent = currentPlayingBtn.dataset.origLabel || currentPlayingBtn.textContent;
        currentPlayingBtn.classList.remove("btn-rec-active");
        currentPlayingBtn = null;
      }}
    }}

    function playMediaUrl(url, btnEl = null) {{
      const a = document.getElementById("audioPlayer");
      if (btnEl && currentPlayingBtn === btnEl && !a.paused) {{
        a.pause();
        resetPlayBtn();
        return;
      }}
      resetPlayBtn();
      if (btnEl) {{
        btnEl.dataset.origLabel = btnEl.dataset.origLabel || btnEl.textContent;
        btnEl.textContent = "⏹️ Roko (Chal Rahi Hai...)";
        btnEl.classList.add("btn-rec-active");
        currentPlayingBtn = btnEl;
      }}
      a.onended = () => resetPlayBtn();
      a.onerror = () => {{ resetPlayBtn(); toast("⚠️ Voice play nahi ho paayi"); }};
      a.src = url;
      a.play().catch(() => {{ resetPlayBtn(); toast("⚠️ Audio play karne ke liye button dabayein"); }});
    }}

    async function speakAssistant(text, onFinished = null) {{
      if (!text) {{ if (onFinished) onFinished(); return; }}
      const wrap = document.getElementById("orbWrap");
      const a = document.getElementById("audioPlayer");
      try {{
        wrap.classList.add("speaking");
        const res = await api("/api/tts", "POST", {{ text }});
        if (res.ok && res.audio_base64) {{
          a.src = "data:" + (res.mime_type || "audio/wav") + ";base64," + res.audio_base64;
          a.onended = () => {{ wrap.classList.remove("speaking"); if (onFinished) onFinished(); }};
          a.onerror = () => {{ wrap.classList.remove("speaking"); if (onFinished) onFinished(); }};
          await a.play();
        }} else {{
          wrap.classList.remove("speaking");
          if (onFinished) onFinished();
        }}
      }} catch {{
        wrap.classList.remove("speaking");
        if (onFinished) onFinished();
      }}
    }}

    // File Attachment Handler
    document.getElementById("bossFileInp").onchange = (e) => {{
      const f = e.target.files[0];
      if (!f) return;
      if (f.size > 4.5 * 1024 * 1024) {{ toast("⚠️ File 4.5 MB se chhoti rakhein"); return; }}
      const r = new FileReader();
      r.onloadend = () => {{
        attachedFile = {{ name: f.name, mime: f.type || "application/octet-stream", b64: String(r.result).split(",")[1] }};
        const b = document.getElementById("attachedBadge");
        b.textContent = "📎 " + f.name + " (✕)";
        b.classList.remove("hidden");
        b.style.cursor = "pointer";
        b.onclick = () => {{ attachedFile = null; b.classList.add("hidden"); document.getElementById("bossFileInp").value = ""; }};
      }};
      r.readAsDataURL(f);
    }};

    async function sendCommand(payload) {{
      const titleEl = document.getElementById("micTitle");
      const replyBox = document.getElementById("replyBox");
      titleEl.textContent = "✦ Live Assistant samajh rahi hai...";
      try {{
        const body = {{
          ...payload,
          sender_label: MY_LABEL,
          file_base64: attachedFile ? attachedFile.b64 : "",
          file_name: attachedFile ? attachedFile.name : "",
          file_mime: attachedFile ? attachedFile.mime : "",
        }};
        const res = await api("/api/assistant", "POST", body);
        titleEl.textContent = "Tap Karein Aur Bol Ke Kaam Dein ya Poochein";
        attachedFile = null;
        document.getElementById("attachedBadge").classList.add("hidden");
        document.getElementById("bossFileInp").value = "";

        replyBox.classList.remove("hidden");
        replyBox.innerHTML = (res.user_transcript ? "🎙️ <em>\\"" + esc(res.user_transcript) + "\\"</em>\\n" : "") +
          "<strong>🤖 Assistant:</strong> " + esc(res.display_reply);

        await syncState();
        if (res.spoken_reply) speakAssistant(res.spoken_reply);
      }} catch (err) {{
        titleEl.textContent = "Tap Karein Aur Bol Ke Kaam Dein ya Poochein";
        toast("⚠️ " + err.message);
      }}
    }}

    // Voice Recording (24kbps crisp Opus so voice notes upload in < 0.3s!)
    async function toggleMic(pendingTaskId = 0, pendingAlertId = "", autoStopMs = 0) {{
      const wrap = document.getElementById("orbWrap");
      const titleEl = document.getElementById("micTitle");
      if (isRec && rec) {{ rec.stop(); return; }}

      try {{
        const stream = await navigator.mediaDevices.getUserMedia({{ audio: true }});
        const mime = MediaRecorder.isTypeSupported("audio/webm;codecs=opus") ? "audio/webm;codecs=opus" : "audio/webm";
        recChunks = [];
        rec = new MediaRecorder(stream, {{ mimeType: mime, audioBitsPerSecond: 24000 }});
        rec.ondataavailable = (e) => {{ if (e.data.size > 0) recChunks.push(e.data); }};
        rec.onstop = () => {{
          isRec = false; wrap.classList.remove("recording");
          stream.getTracks().forEach(t => t.stop());
          const blob = new Blob(recChunks, {{ type: "audio/webm" }});
          if (blob.size < 500) {{ titleEl.textContent = "Tap Karein Aur Bol Ke Kaam Dein ya Poochein"; return; }}
          const fr = new FileReader();
          fr.onloadend = () => {{
            document.getElementById("assistantModal").classList.add("hidden");
            sendCommand({{
              audio_base64: String(fr.result).split(",")[1],
              audio_mime: "audio/webm",
              pending_check_task_id: pendingTaskId,
              pending_alert_id: pendingAlertId,
            }});
          }};
          fr.readAsDataURL(blob);
        }};
        rec.start();
        isRec = true;
        wrap.classList.add("recording");
        titleEl.textContent = pendingTaskId
          ? "🔴 Boliye ('Haan pooch lo' ya 'Rehne do')... Tap to send"
          : "🔴 Bolte rahiye... Khatam hone par phir Tap karein";

        if (autoStopMs > 0) {{
          setTimeout(() => {{ if (isRec && rec) rec.stop(); }}, autoStopMs);
        }}
      }} catch {{
        toast("🎙️ Microphone on nahi ho paaya");
      }}
    }}

    document.getElementById("btnMainMic").onclick = () => toggleMic(0, "", 0);
    document.getElementById("btnTxtSend").onclick = () => {{
      const inp = document.getElementById("txtCmd");
      const v = inp.value.trim();
      if (!v && !attachedFile) return;
      inp.value = "";
      sendCommand({{ text: v || ("Yeh file dekh kar kaam kar do: " + attachedFile.name) }});
    }};
    document.getElementById("txtCmd").addEventListener("keydown", e => {{ if (e.key === "Enter") document.getElementById("btnTxtSend").click(); }});

    window.setFlt = (f) => {{
      flt = f;
      document.getElementById("fltActive").classList.toggle("active", f === "active");
      document.getElementById("fltDone").classList.toggle("active", f === "done");
      renderTasks();
    }};

    window.showTab = (t) => {{
      document.getElementById("secWork").classList.toggle("hidden", t !== "work");
      document.getElementById("secQueries").classList.toggle("hidden", t !== "queries");
      document.getElementById("secTeam").classList.toggle("hidden", t !== "team");
      const tw = document.getElementById("tabWork"), tq = document.getElementById("tabQueries"), tt = document.getElementById("tabTeam");
      if (tw) tw.classList.toggle("active", t === "work");
      if (tq) tq.classList.toggle("active", t === "queries");
      if (tt) tt.classList.toggle("active", t === "team");
    }};

    function showTargetedModal(al) {{
      activeModalAlert = al;
      const modal = document.getElementById("assistantModal");
      document.getElementById("mHead").textContent = al.headline;
      document.getElementById("mSub").textContent = al.spoken_text;

      const vp = document.getElementById("mVoicePlayWrap");
      const act = document.getElementById("mActions");
      vp.innerHTML = ""; vp.classList.add("hidden");
      act.innerHTML = "";

      if (al.voice_media_id) {{
        vp.classList.remove("hidden");
        vp.innerHTML = `<button class="btn btn-voice" onclick="playMediaUrl('${{API_BASE}}/api/media/${{al.voice_media_id}}', this)">▶️ Employee Ki Original Voice Recording Suno</button>`;
      }}

      if (al.kind === "boss_ask_permission") {{
        // Deadline reached! Ask Boss once: "Poochun ki kitna ho gaya?" + Auto-listen hands-free after speaking!
        act.innerHTML = `
          <button class="btn btn-primary" id="btnYesAsk">✅ Haan, Poocho</button>
          <button class="btn" id="btnListenReply">🎙️ Bol Ke Batao</button>
          <button class="btn" id="btnNoDismiss">Baad Mein</button>
        `;
        modal.classList.remove("hidden");

        document.getElementById("btnYesAsk").onclick = async () => {{
          modal.classList.add("hidden");
          await api("/api/alerts/dismiss", "POST", {{ alert_id: al.alert_id }});
          const res = await api("/api/tasks/" + al.task_id + "/ping", "POST", {{ sender_label: MY_LABEL }});
          toast("🗣️ " + al.member_name + " se pooch liya gaya!");
          if (res.spoken_reply) speakAssistant(res.spoken_reply);
          syncState();
        }};
        document.getElementById("btnListenReply").onclick = () => toggleMic(al.task_id, al.alert_id, 5500);
        document.getElementById("btnNoDismiss").onclick = async () => {{
          modal.classList.add("hidden");
          await api("/api/alerts/dismiss", "POST", {{ alert_id: al.alert_id }});
        }};

        // Speak the natural question, then automatically listen for 5 seconds so Boss can just say "Haan pooch lo"!
        speakAssistant(al.spoken_text, () => {{
          if (!modal.classList.contains("hidden") && !isRec) {{
            toggleMic(al.task_id, al.alert_id, 5500);
          }}
        }});
      }} else {{
        // Employee replied with update / voice note OR sent a separate Query!
        const isQueryAlert = al.kind === "new_query" || al.kind === "query_reply";
        act.innerHTML = isQueryAlert
          ? `<button class="btn btn-primary" id="btnOpenQTab">💬 Queries Mein Dekhein / Jawab Dein</button><button class="btn" id="btnOkGotIt">Baad Mein</button>`
          : `<button class="btn btn-primary" id="btnOkGotIt">👍 Theek Hai</button>`;
        modal.classList.remove("hidden");
        const qBtn = document.getElementById("btnOpenQTab");
        if (qBtn) qBtn.onclick = async () => {{
          modal.classList.add("hidden");
          showTab("queries");
          await api("/api/alerts/dismiss", "POST", {{ alert_id: al.alert_id }});
        }};
        document.getElementById("btnOkGotIt").onclick = async () => {{
          modal.classList.add("hidden");
          await api("/api/alerts/dismiss", "POST", {{ alert_id: al.alert_id }});
        }};
        speakAssistant(al.spoken_text);
      }}
    }}

    function renderTasks() {{
      const act = tasks.filter(t => t.status !== "done");
      const dn = tasks.filter(t => t.status === "done");
      document.getElementById("cAct").textContent = act.length;
      document.getElementById("cDone").textContent = dn.length;
      const topTc = document.getElementById("topTaskCnt");
      if (topTc) topTc.textContent = act.length;

      const list = flt === "done" ? dn : act;
      const st = document.getElementById("taskStack");
      if (!list.length) {{
        st.innerHTML = '<div class="glass" style="padding:32px;text-align:center;color:var(--muted);">✦ Abhi koi kaam nahi hai — upar Mic tap karke bol ke kaam dein.</div>';
        return;
      }}

      st.innerHTML = list.map(t => {{
        const bossVoiceBtn = t.boss_voice_id
          ? `<button class="btn" onclick="playMediaUrl('${{API_BASE}}/api/media/${{t.boss_voice_id}}', this)">▶️ Aapki Voice Note</button>`
          : "";
        const bossFileBtn = t.boss_file_id
          ? `<a class="btn" href="${{API_BASE}}/api/media/${{t.boss_file_id}}" target="_blank">📎 ${{esc(t.boss_file_name || "File")}}</a>`
          : "";
        const empVoiceBtn = t.emp_voice_id
          ? `<button class="btn btn-voice" onclick="playMediaUrl('${{API_BASE}}/api/media/${{t.emp_voice_id}}', this)">▶️ ${{esc(t.member_name)}} Ki Voice Suno</button>`
          : "";
        const empFileBtn = t.emp_file_id
          ? `<a class="btn btn-green" href="${{API_BASE}}/api/media/${{t.emp_file_id}}" target="_blank">📥 Edited: ${{esc(t.emp_file_name || "File")}}</a>`
          : "";

        return `
          <div class="glass task-card ${{t.status === "done" ? "done" : ""}}">
            <div class="tc-top">
              <div>
                <div class="who-tag">
                  <span class="av" style="background:${{t.member_color}}">${{esc((t.member_name || "?")[0].toUpperCase())}}</span>
                  <span>${{esc(t.member_name)}}</span>
                  <span>• ${{esc(t.assigned_by)}}</span>
                </div>
                <div class="tc-title">${{esc(t.title)}}</div>
              </div>
              <span class="dl-badge ${{t.is_overdue ? "late" : ""}}">${{t.status === "done" ? "✅ Done" : "⏰ " + (t.eta_friendly || t.deadline_friendly)}}</span>
            </div>

            <div class="voice-strip">
              <div class="vs-row">
                <span style="color:var(--muted);">💬 <strong>Status:</strong> ${{esc(t.eta_note || "Kaam chal raha hai")}}</span>
                <div style="display:flex;gap:6px;flex-wrap:wrap;">${{empVoiceBtn}}${{empFileBtn}}</div>
              </div>
              ${{(bossVoiceBtn || bossFileBtn) ? `<div class="vs-row" style="border-top:1px dashed rgba(15,23,42,0.08);padding-top:6px;"><span style="font-size:12px;color:var(--muted);">Bheja Gaya:</span><div style="display:flex;gap:6px;flex-wrap:wrap;">${{bossVoiceBtn}}${{bossFileBtn}}</div></div>` : ""}}
            </div>

            <div class="tc-foot">
              <div style="display:flex;gap:7px;flex-wrap:wrap;">
                ${{t.status !== "done" ? `<button class="btn btn-primary" data-ping="${{t.id}}">🗣️ Poocho Kitna Hua</button>` : ""}}
                ${{t.status !== "done" ? `<button class="btn btn-green" data-done="${{t.id}}">✅ Done</button>` : ""}}
              </div>
              <button class="btn" style="padding:5px 11px;font-size:11.5px;color:var(--muted);" data-del="${{t.id}}">Delete</button>
            </div>
          </div>
        `;
      }}).join("");

      st.querySelectorAll("[data-ping]").forEach(b => b.onclick = async () => {{
        const r = await api("/api/tasks/" + b.dataset.ping + "/ping", "POST", {{ sender_label: MY_LABEL }});
        toast("🗣️ Employee ko voice check-in bhej diya!");
        if (r.spoken_reply) speakAssistant(r.spoken_reply);
        syncState();
      }});
      st.querySelectorAll("[data-done]").forEach(b => b.onclick = async () => {{
        await api("/api/tasks/" + b.dataset.done + "/employee-reply", "POST", {{ status: "done", actor: MY_LABEL }});
        toast("✅ Completed!");
        syncState();
      }});
      st.querySelectorAll("[data-del]").forEach(b => b.onclick = async () => {{
        await api("/api/tasks/" + b.dataset.del, "DELETE");
        syncState();
      }});
    }}

    window.pickQTarget = (type, id, role, label) => {{
      qTarget = {{ type, id: Number(id || 0), role: role || "", label }};
      renderQueries();
    }};

    async function sendBossNewQuery(payload) {{
      try {{
        toast("💬 Query bheji ja rahi hai...");
        const res = await api("/api/queries", "POST", {{
          from_type: "ROLE",
          from_role: MY_ROLE_KEY,
          from_label: MY_LABEL,
          to_type: qTarget.type,
          to_role: qTarget.role,
          to_member_id: qTarget.id,
          to_label: qTarget.id > 0 || qTarget.role ? qTarget.label : "",
          ...payload,
        }});
        toast("✅ Query " + (res.to_label || "Team") + " ko chali gayi! (Task mein add nahi hui)");
        syncState();
      }} catch (err) {{
        toast("⚠️ " + err.message);
      }}
    }}

    document.getElementById("btnBossQuerySend").onclick = () => {{
      const inp = document.getElementById("inpBossQueryTxt");
      const v = inp.value.trim();
      if (!v) return;
      inp.value = "";
      sendBossNewQuery({{ text: v }});
    }};
    document.getElementById("inpBossQueryTxt").addEventListener("keydown", e => {{
      if (e.key === "Enter") document.getElementById("btnBossQuerySend").click();
    }});

    document.getElementById("btnBossQueryMic").onclick = async () => {{
      const btn = document.getElementById("btnBossQueryMic");
      if (qRec && qReplyRecId === -1) {{ qRec.stop(); return; }}
      try {{
        const stream = await navigator.mediaDevices.getUserMedia({{ audio: true }});
        const mime = MediaRecorder.isTypeSupported("audio/webm;codecs=opus") ? "audio/webm;codecs=opus" : "audio/webm";
        qRecChunks = []; qReplyRecId = -1;
        qRec = new MediaRecorder(stream, {{ mimeType: mime, audioBitsPerSecond: 24000 }});
        qRec.ondataavailable = e => {{ if (e.data.size > 0) qRecChunks.push(e.data); }};
        qRec.onstop = () => {{
          qRec = null; qReplyRecId = 0;
          btn.textContent = "🎙️ Bol Ke Query Bhejein";
          btn.classList.remove("btn-rec-active");
          stream.getTracks().forEach(t => t.stop());
          const blob = new Blob(qRecChunks, {{ type: "audio/webm" }});
          if (blob.size < 500) return;
          const fr = new FileReader();
          fr.onloadend = () => sendBossNewQuery({{ audio_base64: String(fr.result).split(",")[1], audio_mime: "audio/webm" }});
          fr.readAsDataURL(blob);
        }};
        qRec.start();
        btn.textContent = "🔴 Bol Rahe Hain... Bhejne Ke Liye Tap Karein";
        btn.classList.add("btn-rec-active");
      }} catch {{ toast("🎙️ Microphone Allow karein"); }}
    }};

    window.replyQueryText = async (qid) => {{
      const inp = document.getElementById("qRepInp_" + qid);
      if (!inp || !inp.value.trim()) return;
      const v = inp.value.trim();
      inp.value = "";
      await api("/api/queries/" + qid + "/reply", "POST", {{ reply_by: MY_LABEL, text: v }});
      toast("✅ Jawab bhej diya gaya!");
      syncState();
    }};

    window.replyQueryVoice = async (qid) => {{
      const btn = document.getElementById("qRepMic_" + qid);
      if (qRec && qReplyRecId === qid) {{ qRec.stop(); return; }}
      try {{
        const stream = await navigator.mediaDevices.getUserMedia({{ audio: true }});
        const mime = MediaRecorder.isTypeSupported("audio/webm;codecs=opus") ? "audio/webm;codecs=opus" : "audio/webm";
        qRecChunks = []; qReplyRecId = qid;
        qRec = new MediaRecorder(stream, {{ mimeType: mime, audioBitsPerSecond: 24000 }});
        qRec.ondataavailable = e => {{ if (e.data.size > 0) qRecChunks.push(e.data); }};
        qRec.onstop = () => {{
          qRec = null; qReplyRecId = 0;
          stream.getTracks().forEach(t => t.stop());
          const blob = new Blob(qRecChunks, {{ type: "audio/webm" }});
          if (blob.size < 500) return;
          toast("✦ Voice jawab bheja ja raha hai...");
          const fr = new FileReader();
          fr.onloadend = async () => {{
            await api("/api/queries/" + qid + "/reply", "POST", {{
              reply_by: MY_LABEL,
              audio_base64: String(fr.result).split(",")[1],
              audio_mime: "audio/webm",
            }});
            toast("✅ Voice jawab chala gaya!");
            syncState();
          }};
          fr.readAsDataURL(blob);
        }};
        qRec.start();
        if (btn) {{ btn.textContent = "🔴 Bol Rahe Hain... Tap To Send"; btn.classList.add("btn-rec-active"); }}
      }} catch {{ toast("🎙️ Microphone Allow karein"); }}
    }};

    window.bossFastQueryReply = async (qid, txt) => {{
      await api("/api/queries/" + qid + "/reply", "POST", {{ reply_by: MY_LABEL, text: txt }});
      toast("⚡ Jawab bhej diya: " + txt);
      syncState();
    }};

    window.openOfflineMemory = () => {{
      if (window.chrome && window.chrome.webview) {{
        window.chrome.webview.postMessage("OPEN_MEMORY_FOLDER");
        toast("📂 PC Offline Memory Folder khul raha hai...");
      }} else {{
        const snap = localStorage.getItem("offline_cache_" + MY_ROLE_KEY) || "{{}}";
        const blob = new Blob([snap], {{ type: "application/json" }});
        const a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = "Office_Offline_Memory_" + MY_ROLE_KEY + ".json";
        a.click();
        toast("💾 Offline Memory backup download ho gaya!");
      }}
    }};

    window.deleteQuery = async (qid) => {{
      await api("/api/queries/" + qid, "DELETE");
      syncState();
    }};

    function renderQueries() {{
      const myQueries = MY_ROLE_KEY === "MAKER"
        ? queries
        : queries.filter(q => q.to_role === MY_ROLE_KEY || q.from_role === MY_ROLE_KEY);

      const openCnt = myQueries.filter(q => q.status === "open").length;
      const topQc = document.getElementById("topQueryCnt");
      if (topQc) topQc.textContent = openCnt;

      const pillsEl = document.getElementById("qTargetPills");
      if (pillsEl) {{
        if (!qTarget.id && !qTarget.role && members.length) {{
          // keep Auto or selected
        }}
        let html = `<button class="name-pill ${{qTarget.id === 0 && !qTarget.role ? "active" : ""}}" onclick="pickQTarget('EMPLOYEE', 0, '', 'Auto')">✨ Naam Bol Ke Auto</button>`;
        html += members.map(m =>
          `<button class="name-pill ${{qTarget.type === 'EMPLOYEE' && qTarget.id === m.id ? "active" : ""}}" onclick="pickQTarget('EMPLOYEE', ${{m.id}}, '', '${{esc(m.name)}}')">👤 ${{esc(m.name)}}</button>`
        ).join("");
        if (MY_ROLE_KEY === "MAKER") {{
          html += `<button class="name-pill ${{qTarget.role === 'BOSS1' ? "active" : ""}}" onclick="pickQTarget('ROLE', 0, 'BOSS1', 'Boss 1')">👔 Boss 1</button>`;
          html += `<button class="name-pill ${{qTarget.role === 'BOSS2' ? "active" : ""}}" onclick="pickQTarget('ROLE', 0, 'BOSS2', 'Boss 2')">👔 Boss 2</button>`;
        }}
        pillsEl.innerHTML = html;
      }}

      const st = document.getElementById("queryStack");
      if (!st || qRec) return;
      if (!myQueries.length) {{
        st.innerHTML = '<div class="glass" style="padding:32px;text-align:center;color:var(--muted);">💬 Abhi koi Query ya Doubt nahi hai.</div>';
        return;
      }}

      st.innerHTML = myQueries.map(q => `
        <div class="glass task-card">
          <div class="tc-top">
            <div>
              <div class="who-tag">
                <span>💬 <strong>${{esc(q.from_label)}}</strong> → <strong>${{esc(q.to_label)}}</strong></span>
                <span>• ${{esc(q.created_friendly)}}</span>
              </div>
              <div class="tc-title" style="text-decoration:none;">❓ ${{esc(q.question_text)}}</div>
            </div>
            <span class="dl-badge ${{q.status === "open" ? "late" : ""}}">${{q.status === "open" ? "🟡 Jawab Baaki" : "🟢 Answered"}}</span>
          </div>

          ${{q.question_voice_id ? `<div style="margin-top:9px;"><button class="btn btn-voice" onclick="playMediaUrl('${{API_BASE}}/api/media/${{q.question_voice_id}}', this)">▶️ ${{esc(q.from_label)}} Ki Voice Query Suno</button></div>` : ""}}

          ${{q.reply_text ? `
            <div class="voice-strip" style="background:rgba(220,252,231,0.55);border-color:rgba(134,239,172,0.8);">
              <div class="vs-row">
                <span>✅ <strong>${{esc(q.reply_by || "Jawab")}}:</strong> ${{esc(q.reply_text)}}</span>
                ${{q.reply_voice_id ? `<button class="btn btn-green" onclick="playMediaUrl('${{API_BASE}}/api/media/${{q.reply_voice_id}}', this)">▶️ Voice Jawab Suno</button>` : ""}}
              </div>
            </div>
          ` : ""}}

          <div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:10px;">
            <button type="button" class="fast-chip" onclick="bossFastQueryReply(${{q.id}}, 'Okay, kar do')">👍 Okay, Kar Do</button>
            <button type="button" class="fast-chip" onclick="bossFastQueryReply(${{q.id}}, 'Theek hai')">👌 Theek Hai</button>
            <button type="button" class="fast-chip" onclick="bossFastQueryReply(${{q.id}}, 'Haan, bhej do')">⚡ Haan, Bhej Do</button>
            <button type="button" class="fast-chip" onclick="bossFastQueryReply(${{q.id}}, 'Ruko, abhi batata hoon')">⏳ Ruko, Batata Hoon</button>
          </div>

          <div class="tc-foot">
            <div style="display:flex;gap:7px;flex-wrap:wrap;flex:1;align-items:center;">
              <button id="qRepMic_${{q.id}}" type="button" class="btn btn-voice" onclick="replyQueryVoice(${{q.id}})">🎙️ Bol Ke Jawab Dein</button>
              <input id="qRepInp_${{q.id}}" type="text" class="g-input" style="flex:1;min-width:160px;padding:7px 12px;border-radius:999px;" placeholder="Ya likh kar jawab dein..." onkeydown="if(event.key==='Enter')replyQueryText(${{q.id}})" />
              <button type="button" class="btn btn-primary" onclick="replyQueryText(${{q.id}})">Reply ↑</button>
            </div>
            <button type="button" class="btn" style="padding:5px 11px;font-size:11.5px;color:var(--muted);" onclick="deleteQuery(${{q.id}})">Delete</button>
          </div>
        </div>
      `).join("");
    }}

    function renderRoster() {{
      const el = document.getElementById("empList");
      if (!el) return;
      el.innerHTML = members.map(m => `
        <div style="display:flex;justify-content:space-between;align-items:center;padding:9px 14px;border-radius:14px;background:rgba(255,255,255,0.68);">
          <strong>👤 ${{esc(m.name)}}</strong>
          <button class="btn" style="padding:4px 10px;font-size:11.5px;" data-rm="${{m.id}}">Remove</button>
        </div>
      `).join("");
      el.querySelectorAll("[data-rm]").forEach(b => b.onclick = async () => {{
        await api("/api/members/" + b.dataset.rm, "DELETE");
        syncState();
      }});
    }}

    const UI_VER = "v3.4";
    async function syncState() {{
      try {{
        const d = await api("/api/bootstrap?role=" + MY_ROLE_KEY);
        if (d.ui_version && d.ui_version !== UI_VER) {{ location.reload(); return; }}
        try {{ localStorage.setItem("offline_cache_" + MY_ROLE_KEY, JSON.stringify(d)); }} catch {{}}
        try {{ if (window.chrome && window.chrome.webview) window.chrome.webview.postMessage("SYNC_NOW"); }} catch {{}}
        settings = d.settings; members = d.members || []; tasks = d.tasks || []; queries = d.queries || [];
        document.getElementById("clk").textContent = (d.in_office_hours ? "🟢 10 AM – 9 PM • " : "🌙 Quiet Hours • ") + d.now_display + " • 💾 Auto-Saved";
        const vs = document.getElementById("voiceSel");
        if (vs && settings.gemini_voice) vs.value = settings.gemini_voice;
        renderTasks();
        renderQueries();
        renderRoster();

        if (d.my_alerts && d.my_alerts.length) {{
          const top = d.my_alerts[0];
          if (!seenAlerts.has(top.alert_id)) {{
            seenAlerts.add(top.alert_id);
            showTargetedModal(top);
          }}
        }}
      }} catch {{
        // Offline Fallback: Load saved memory from localStorage so PC works offline too!
        try {{
          const cached = JSON.parse(localStorage.getItem("offline_cache_" + MY_ROLE_KEY) || "null");
          if (cached) {{
            settings = cached.settings || {{}}; members = cached.members || []; tasks = cached.tasks || []; queries = cached.queries || [];
            document.getElementById("clk").textContent = "📴 Offline Local Memory Mode";
            renderTasks(); renderQueries(); renderRoster();
          }}
        }} catch {{}}
      }}
    }}

    const addBtn = document.getElementById("btnAddEmp");
    if (addBtn) addBtn.onclick = async () => {{
      const inp = document.getElementById("newEmpName");
      if (!inp.value.trim()) return;
      await api("/api/members", "POST", {{ name: inp.value.trim() }});
      inp.value = ""; toast("👤 Employee added!"); syncState();
    }};
    const vtBtn = document.getElementById("btnVoiceTest");
    if (vtBtn) vtBtn.onclick = async () => {{
      const v = document.getElementById("voiceSel").value;
      await api("/api/settings", "POST", {{ gemini_voice: v }});
      speakAssistant("Boss, aapne Rahul ko Proforma Invoice ka kaam diya tha, time ho gaya hai. Poochun ki kitna ho gaya?");
    }};
    const ksBtn = document.getElementById("btnKeySave");
    if (ksBtn) ksBtn.onclick = async () => {{
      const v = document.getElementById("keyInp").value.trim();
      if (!v) return;
      await api("/api/gemini-key", "POST", {{ api_key: v }});
      document.getElementById("keyInp").value = "";
      toast("🔑 Key Updated!");
    }};

    syncState();
    setInterval(syncState, 9000);
  </script>
</body>
</html>"""


def build_employee_html() -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Employee Inbox — Voice & Tasks</title>
  <style>{LIQUID_CSS}</style>
</head>
<body>
  <div class="aurora"><div class="orb a"></div><div class="orb b"></div><div class="orb c"></div></div>

  <div class="shell">
    <header class="glass topbar">
      <div class="brand">
        <div class="logo-dot">🎧</div>
        <div>
          <div class="b-title">My Office Work Inbox</div>
          <div class="b-sub" id="eClk">Sirf aapke kaam & Sir ki voice recordings</div>
        </div>
      </div>
      <div style="display:flex;align-items:center;gap:7px;">
        <span class="dl-badge" id="myNameBadge">Apna Naam Chunein</span>
        <button type="button" class="btn" style="padding:6px 11px;font-size:11.5px;" onclick="openEmpOfflineMemory()" title="PC Offline Memory Folder kholein">💾 Local Memory</button>
      </div>
    </header>

    <!-- SELECT MY NAME ONCE (REMEMBERED FOREVER) -->
    <div class="glass" style="padding:16px 18px;margin-bottom:14px;">
      <div style="font-size:12px;font-weight:700;color:var(--muted);margin-bottom:8px;">👋 Aap Kaun Hain? (1 Baar Tap Karein — Sirf Aapke Notifications Aayenge):</div>
      <div id="namePills" class="pills"></div>
    </div>

    <!-- SWITCH BETWEEN MY TASKS AND SEPARATE QUERIES / DOUBTS -->
    <div style="display:flex;justify-content:space-between;align-items:center;margin:0 4px 12px;">
      <div class="seg">
        <button class="active" id="empTabTasks" onclick="showEmpTab('tasks')">📋 Mere Kaam (<span id="empTaskCnt">0</span>)</button>
        <button id="empTabQueries" onclick="showEmpTab('queries')">💬 Query / Doubt (<span id="empQueryCnt">0</span>)</button>
      </div>
    </div>

    <div id="empStack" class="stack"></div>

    <!-- EMPLOYEE SEPARATE QUERY / DOUBT SECTION -->
    <section id="empSecQueries" class="hidden">
      <div class="glass" style="padding:18px 20px;margin-bottom:14px;">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px;">
          <h3 style="font-size:16px;">💬 Sir Se Query / Doubt Poochein</h3>
          <span class="dl-badge">Task Se Alag</span>
        </div>
        <div style="font-size:12px;color:var(--muted);margin-bottom:10px;">Kisse poochna hai chunein, phir bol ke ya likh ke bhej dein:</div>
        <div class="pills" style="margin-bottom:12px;">
          <button class="name-pill active" id="eqTo_BOSS1" onclick="setEmpQueryTarget('BOSS1', 'Boss 1')">👔 Boss 1</button>
          <button class="name-pill" id="eqTo_BOSS2" onclick="setEmpQueryTarget('BOSS2', 'Boss 2')">👔 Boss 2</button>
          <button class="name-pill" id="eqTo_MAKER" onclick="setEmpQueryTarget('MAKER', 'Maker')">✦ Maker / Coordinator</button>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;">
          <button id="btnEmpNewQMic" type="button" class="btn btn-voice" style="padding:10px 16px;">
            🎙️ Bol Ke Query Bhejo
          </button>
          <div class="input-pill" style="margin-top:0;flex:1;min-width:200px;">
            <input id="inpEmpNewQTxt" type="text" placeholder="Ya yahan apna sawal/doubt likhein..." autocomplete="off" />
            <button id="btnEmpNewQSend" type="button" class="btn btn-primary">Send 💬</button>
          </div>
        </div>
      </div>

      <div id="empQueryStack" class="stack"></div>
    </section>
  </div>

  <!-- TARGETED ALERT MODAL FOR THIS EMPLOYEE ONLY -->
  <div id="empModal" class="overlay hidden">
    <div class="modal-card">
      <div class="orb-holder speaking" style="width:64px;height:64px;margin-bottom:10px;">
        <div class="orb-halo"></div>
        <div class="mic-orb" style="width:56px;height:56px;font-size:22px;">🎙️</div>
      </div>
      <h3 style="font-size:17.5px;margin-bottom:6px;" id="emHead">Naya Message</h3>
      <p style="font-size:13.5px;color:var(--muted);margin-bottom:12px;" id="emSub"></p>
      <div id="emBossVoice" style="margin-bottom:12px;" class="hidden"></div>

      <!-- 1-TAP FAST WORDS INSIDE POPUP -->
      <div style="font-size:11.5px;font-weight:700;color:var(--muted);margin-bottom:7px;">⚡ 1-Click Turant Jawab Bhejein:</div>
      <div id="emFastWords" class="fast-words-wrap"></div>

      <div style="display:flex;gap:8px;justify-content:center;flex-wrap:wrap;">
        <button class="btn btn-primary" id="emReplyVoice">🎙️ Bol Ke Sir Ko Update Bhejo</button>
        <button class="btn" id="emClose">Dekh Liya</button>
      </div>
    </div>
  </div>

  <audio id="empAudio" class="hidden"></audio>
  <div id="toastEl" class="toast hidden"></div>

  <script>
    const API_BASE = "{API_BASE}";
    let myId = Number(new URLSearchParams(location.search).get("m") || localStorage.getItem("my_emp_id") || 0);
    let myName = localStorage.getItem("my_emp_name") || "";
    let members = [], tasks = [], queries = [], seenAlerts = new Set();
    let recTaskId = 0, rec = null, chunks = [], empFiles = {{}};
    let empTab = "tasks", empQToRole = "BOSS1", empQToLabel = "Boss 1";
    let empQRec = null, empQChunks = [], empQReplyId = 0;

    function toast(m) {{ const e = document.getElementById("toastEl"); e.textContent = m; e.classList.remove("hidden"); setTimeout(() => e.classList.add("hidden"), 3200); }}
    function esc(s) {{ return String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); }}

    let activeEmpBtn = null;
    function resetEmpPlayBtn() {{
      if (activeEmpBtn) {{
        activeEmpBtn.textContent = activeEmpBtn.dataset.origLabel || activeEmpBtn.textContent;
        activeEmpBtn.classList.remove("btn-rec-active");
        activeEmpBtn = null;
      }}
    }}

    function playUrl(url, onEnd = null, btnEl = null) {{
      const a = document.getElementById("empAudio");
      if (btnEl && activeEmpBtn === btnEl && !a.paused) {{
        a.pause();
        resetEmpPlayBtn();
        return;
      }}
      resetEmpPlayBtn();
      if (btnEl) {{
        btnEl.dataset.origLabel = btnEl.dataset.origLabel || btnEl.textContent;
        btnEl.textContent = "⏹️ Roko (Sir Ki Voice...)";
        btnEl.classList.add("btn-rec-active");
        activeEmpBtn = btnEl;
      }}
      a.onended = () => {{ resetEmpPlayBtn(); if (onEnd) onEnd(); }};
      a.onerror = () => {{ resetEmpPlayBtn(); if (onEnd) onEnd(); }};
      a.src = url;
      a.play().catch(() => {{ resetEmpPlayBtn(); if (onEnd) onEnd(); }});
    }}

    function notifyNativeHostMember(id) {{
      try {{
        if (window.chrome && window.chrome.webview) {{
          window.chrome.webview.postMessage("MEMBER:" + String(id || 0));
        }}
      }} catch {{}}
    }}

    async function speakTts(text, onEnd = null) {{
      try {{
        const r = await (await fetch(API_BASE + "/api/tts", {{ method: "POST", headers: {{"Content-Type":"application/json"}}, body: JSON.stringify({{ text }}) }})).json();
        if (r.ok && r.audio_base64) {{
          playUrl("data:" + (r.mime_type || "audio/wav") + ";base64," + r.audio_base64, onEnd);
        }} else if (onEnd) onEnd();
      }} catch {{ if (onEnd) onEnd(); }}
    }}

    window.selectMe = (id, name) => {{
      myId = Number(id); myName = name;
      localStorage.setItem("my_emp_id", String(myId));
      localStorage.setItem("my_emp_name", myName);
      notifyNativeHostMember(myId);
      syncEmp();
    }};

    window.attachEmpFile = (tid, inp) => {{
      const f = inp.files[0];
      if (!f) return;
      const fr = new FileReader();
      fr.onloadend = () => {{
        empFiles[tid] = {{ name: f.name, mime: f.type || "application/octet-stream", b64: String(fr.result).split(",")[1] }};
        toast("📎 File selected: " + f.name + " — Ab Voice ya Done dabayein!");
        renderEmpTasks();
      }};
      fr.readAsDataURL(f);
    }};

    window.recordReply = async (tid) => {{
      const btn = document.getElementById("recBtn_" + tid);
      if (rec && recTaskId === tid) {{
        rec.stop();
        return;
      }}
      try {{
        const stream = await navigator.mediaDevices.getUserMedia({{ audio: true }});
        const mime = MediaRecorder.isTypeSupported("audio/webm;codecs=opus") ? "audio/webm;codecs=opus" : "audio/webm";
        chunks = []; recTaskId = tid;
        rec = new MediaRecorder(stream, {{ mimeType: mime, audioBitsPerSecond: 24000 }});
        rec.ondataavailable = e => {{ if (e.data.size > 0) chunks.push(e.data); }};
        rec.onstop = () => {{
          rec = null; recTaskId = 0;
          stream.getTracks().forEach(t => t.stop());
          const blob = new Blob(chunks, {{ type: "audio/webm" }});
          if (blob.size < 500) return;
          toast("✦ Aapka voice note Sir ko bheja ja raha hai...");
          const fr = new FileReader();
          fr.onloadend = async () => {{
            const fObj = empFiles[tid] || null;
            await fetch(API_BASE + "/api/tasks/" + tid + "/employee-reply", {{
              method: "POST",
              headers: {{ "Content-Type": "application/json" }},
              body: JSON.stringify({{
                actor: myName || "Employee",
                audio_base64: String(fr.result).split(",")[1],
                audio_mime: "audio/webm",
                file_base64: fObj ? fObj.b64 : "",
                file_name: fObj ? fObj.name : "",
                file_mime: fObj ? fObj.mime : "",
              }}),
            }});
            delete empFiles[tid];
            toast("✅ Aapki Voice Update Sir ke paas chali gayi!");
            syncEmp();
          }};
          fr.readAsDataURL(blob);
        }};
        rec.start();
        if (btn) {{ btn.textContent = "🔴 Bol Rahe Hain... Bhejne Ke Liye Tap Karein"; btn.classList.add("btn-rec-active"); }}
      }} catch {{ toast("🎙️ Microphone Allow karein"); }}
    }};

    window.openEmpOfflineMemory = () => {{
      if (window.chrome && window.chrome.webview) {{
        window.chrome.webview.postMessage("OPEN_MEMORY_FOLDER");
        toast("📂 PC Offline Memory Folder khul raha hai...");
      }} else {{
        const snap = localStorage.getItem("offline_cache_EMP") || "{{}}";
        const blob = new Blob([snap], {{ type: "application/json" }});
        const a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = "Office_Offline_Memory_Employee.json";
        a.click();
        toast("💾 Offline Memory backup download ho gaya!");
      }}
    }};

    window.sendFastTaskWord = async (tid, textMsg, statusVal = "in_progress", addMins = 0, alertId = "") => {{
      const modal = document.getElementById("empModal");
      modal.classList.add("hidden");
      try {{ document.getElementById("empAudio").pause(); resetEmpPlayBtn(); }} catch {{}}
      toast("⚡ Bhej rahe hain: \\"" + textMsg + "\\"...");
      if (alertId) {{
        fetch(API_BASE + "/api/alerts/dismiss", {{ method: "POST", headers: {{"Content-Type":"application/json"}}, body: JSON.stringify({{ alert_id: alertId }}) }}).catch(() => {{}});
      }}
      const fObj = empFiles[tid] || null;
      await fetch(API_BASE + "/api/tasks/" + tid + "/employee-reply", {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify({{
          fast_reply: true,
          actor: myName || "Employee",
          text: textMsg,
          status: statusVal,
          eta_add_mins: addMins,
          file_base64: fObj ? fObj.b64 : "",
          file_name: fObj ? fObj.name : "",
          file_mime: fObj ? fObj.mime : "",
        }}),
      }});
      delete empFiles[tid];
      toast("✅ Sir ko update chala gaya: \\"" + textMsg + "\\"");
      syncEmp();
    }};

    window.sendFastQueryWord = async (qid, textMsg, alertId = "") => {{
      const modal = document.getElementById("empModal");
      modal.classList.add("hidden");
      try {{ document.getElementById("empAudio").pause(); resetEmpPlayBtn(); }} catch {{}}
      if (alertId) {{
        fetch(API_BASE + "/api/alerts/dismiss", {{ method: "POST", headers: {{"Content-Type":"application/json"}}, body: JSON.stringify({{ alert_id: alertId }}) }}).catch(() => {{}});
      }}
      await fetch(API_BASE + "/api/queries/" + qid + "/reply", {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify({{ reply_by: myName || "Employee", text: textMsg }}),
      }});
      toast("✅ Sir ko jawab chala gaya: \\"" + textMsg + "\\"");
      syncEmp();
    }};

    window.markTaskDone = async (tid) => {{
      const fObj = empFiles[tid] || null;
      await fetch(API_BASE + "/api/tasks/" + tid + "/employee-reply", {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify({{
          status: "done",
          actor: myName || "Employee",
          file_base64: fObj ? fObj.b64 : "",
          file_name: fObj ? fObj.name : "",
          file_mime: fObj ? fObj.mime : "",
        }}),
      }});
      delete empFiles[tid];
      toast("✅ Kaam Done mark ho gaya aur Sir ko update chala gaya!");
      syncEmp();
    }};

    window.showEmpTab = (t) => {{
      empTab = t;
      document.getElementById("empStack").classList.toggle("hidden", t !== "tasks");
      document.getElementById("empSecQueries").classList.toggle("hidden", t !== "queries");
      document.getElementById("empTabTasks").classList.toggle("active", t === "tasks");
      document.getElementById("empTabQueries").classList.toggle("active", t === "queries");
    }};

    window.setEmpQueryTarget = (role, label) => {{
      empQToRole = role; empQToLabel = label;
      ["BOSS1", "BOSS2", "MAKER"].forEach(r => {{
        const el = document.getElementById("eqTo_" + r);
        if (el) el.classList.toggle("active", r === role);
      }});
    }};

    async function submitEmpNewQuery(payload) {{
      if (!myId) {{ toast("👆 Pehle upar apna naam select karein!"); return; }}
      toast("💬 Aapki query " + empQToLabel + " ko bheji ja rahi hai...");
      await fetch(API_BASE + "/api/queries", {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify({{
          from_type: "EMPLOYEE",
          from_role: "EMPLOYEE",
          from_member_id: myId,
          from_label: myName || "Employee",
          to_type: "ROLE",
          to_role: empQToRole,
          to_label: empQToLabel,
          ...payload,
        }}),
      }});
      toast("✅ Aapki Query " + empQToLabel + " ke paas chali gayi!");
      syncEmp();
    }}

    document.getElementById("btnEmpNewQSend").onclick = () => {{
      const inp = document.getElementById("inpEmpNewQTxt");
      const v = inp.value.trim();
      if (!v) return;
      inp.value = "";
      submitEmpNewQuery({{ text: v }});
    }};
    document.getElementById("inpEmpNewQTxt").addEventListener("keydown", e => {{
      if (e.key === "Enter") document.getElementById("btnEmpNewQSend").click();
    }});

    document.getElementById("btnEmpNewQMic").onclick = async () => {{
      if (!myId) {{ toast("👆 Pehle upar apna naam select karein!"); return; }}
      const btn = document.getElementById("btnEmpNewQMic");
      if (empQRec && empQReplyId === -1) {{ empQRec.stop(); return; }}
      try {{
        const stream = await navigator.mediaDevices.getUserMedia({{ audio: true }});
        const mime = MediaRecorder.isTypeSupported("audio/webm;codecs=opus") ? "audio/webm;codecs=opus" : "audio/webm";
        empQChunks = []; empQReplyId = -1;
        empQRec = new MediaRecorder(stream, {{ mimeType: mime, audioBitsPerSecond: 24000 }});
        empQRec.ondataavailable = e => {{ if (e.data.size > 0) empQChunks.push(e.data); }};
        empQRec.onstop = () => {{
          empQRec = null; empQReplyId = 0;
          btn.textContent = "🎙️ Bol Ke Query Bhejo";
          btn.classList.remove("btn-rec-active");
          stream.getTracks().forEach(t => t.stop());
          const blob = new Blob(empQChunks, {{ type: "audio/webm" }});
          if (blob.size < 500) return;
          const fr = new FileReader();
          fr.onloadend = () => submitEmpNewQuery({{ audio_base64: String(fr.result).split(",")[1], audio_mime: "audio/webm" }});
          fr.readAsDataURL(blob);
        }};
        empQRec.start();
        btn.textContent = "🔴 Bol Rahe Hain... Bhejne Ke Liye Tap Karein";
        btn.classList.add("btn-rec-active");
      }} catch {{ toast("🎙️ Microphone Allow karein"); }}
    }};

    window.empReplyQueryText = async (qid) => {{
      const inp = document.getElementById("eqRepInp_" + qid);
      if (!inp || !inp.value.trim()) return;
      const v = inp.value.trim(); inp.value = "";
      await fetch(API_BASE + "/api/queries/" + qid + "/reply", {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify({{ reply_by: myName || "Employee", text: v }}),
      }});
      toast("✅ Jawab chala gaya!");
      syncEmp();
    }};

    window.empReplyQueryVoice = async (qid) => {{
      const btn = document.getElementById("eqRepMic_" + qid);
      if (empQRec && empQReplyId === qid) {{ empQRec.stop(); return; }}
      try {{
        const stream = await navigator.mediaDevices.getUserMedia({{ audio: true }});
        const mime = MediaRecorder.isTypeSupported("audio/webm;codecs=opus") ? "audio/webm;codecs=opus" : "audio/webm";
        empQChunks = []; empQReplyId = qid;
        empQRec = new MediaRecorder(stream, {{ mimeType: mime, audioBitsPerSecond: 24000 }});
        empQRec.ondataavailable = e => {{ if (e.data.size > 0) empQChunks.push(e.data); }};
        empQRec.onstop = () => {{
          empQRec = null; empQReplyId = 0;
          stream.getTracks().forEach(t => t.stop());
          const blob = new Blob(empQChunks, {{ type: "audio/webm" }});
          if (blob.size < 500) return;
          toast("✦ Aapka voice jawab bheja ja raha hai...");
          const fr = new FileReader();
          fr.onloadend = async () => {{
            await fetch(API_BASE + "/api/queries/" + qid + "/reply", {{
              method: "POST",
              headers: {{ "Content-Type": "application/json" }},
              body: JSON.stringify({{
                reply_by: myName || "Employee",
                audio_base64: String(fr.result).split(",")[1],
                audio_mime: "audio/webm",
              }}),
            }});
            toast("✅ Voice jawab Sir ke paas chala gaya!");
            syncEmp();
          }};
          fr.readAsDataURL(blob);
        }};
        empQRec.start();
        if (btn) {{ btn.textContent = "🔴 Bol Rahe Hain... Tap To Send"; btn.classList.add("btn-rec-active"); }}
      }} catch {{ toast("🎙️ Microphone Allow karein"); }}
    }};

    function renderEmpQueries() {{
      const mineQ = myId ? queries.filter(q => q.from_member_id === myId || q.to_member_id === myId) : [];
      const openQ = mineQ.filter(q => q.status === "open").length;
      const qcEl = document.getElementById("empQueryCnt");
      if (qcEl) qcEl.textContent = openQ;

      const st = document.getElementById("empQueryStack");
      if (!st || empQRec) return;
      if (!myId) {{
        st.innerHTML = '<div class="glass" style="padding:32px;text-align:center;color:var(--muted);">👆 Upar apna naam select karein.</div>';
        return;
      }}
      if (!mineQ.length) {{
        st.innerHTML = '<div class="glass" style="padding:32px;text-align:center;color:var(--muted);">💬 Abhi koi Query nahi hai — upar bol ke ya likh ke Boss se pooch sakte hain.</div>';
        return;
      }}

      st.innerHTML = mineQ.map(q => `
        <div class="glass task-card">
          <div class="tc-top">
            <div>
              <div class="who-tag">
                <span>💬 <strong>${{esc(q.from_label)}}</strong> → <strong>${{esc(q.to_label)}}</strong></span>
                <span>• ${{esc(q.created_friendly)}}</span>
              </div>
              <div class="tc-title" style="text-decoration:none;">❓ ${{esc(q.question_text)}}</div>
            </div>
            <span class="dl-badge ${{q.status === "open" ? "late" : ""}}">${{q.status === "open" ? "🟡 Jawab Baaki" : "🟢 Answered"}}</span>
          </div>

          ${{q.question_voice_id ? `<div style="margin-top:9px;"><button class="btn btn-voice" onclick="playUrl('${{API_BASE}}/api/media/${{q.question_voice_id}}', null, this)">▶️ Original Voice Query Suno</button></div>` : ""}}

          ${{q.reply_text ? `
            <div class="voice-strip" style="background:rgba(220,252,231,0.55);border-color:rgba(134,239,172,0.8);">
              <div class="vs-row">
                <span>✅ <strong>${{esc(q.reply_by || "Jawab")}}:</strong> ${{esc(q.reply_text)}}</span>
                ${{q.reply_voice_id ? `<button class="btn btn-green" onclick="playUrl('${{API_BASE}}/api/media/${{q.reply_voice_id}}', null, this)">▶️ Voice Jawab Suno</button>` : ""}}
              </div>
            </div>
          ` : ""}}

          <div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:10px;">
            <button type="button" class="fast-chip" onclick="sendFastQueryWord(${{q.id}}, 'Okay Sir, samajh gaya')">👍 Okay, Samajh Gaya</button>
            <button type="button" class="fast-chip" onclick="sendFastQueryWord(${{q.id}}, 'Abhi de raha hoon Sir')">⚡ Abhi De Raha Hoon</button>
            <button type="button" class="fast-chip" onclick="sendFastQueryWord(${{q.id}}, 'Theek hai Sir')">👌 Theek Hai</button>
            <button type="button" class="fast-chip" onclick="sendFastQueryWord(${{q.id}}, 'Haan Sir')">✅ Haan Sir</button>
          </div>

          <div class="tc-foot">
            <div style="display:flex;gap:7px;flex-wrap:wrap;width:100%;align-items:center;">
              <button id="eqRepMic_${{q.id}}" type="button" class="btn btn-voice" onclick="empReplyQueryVoice(${{q.id}})">🎙️ Bol Ke Jawab Bhejo</button>
              <input id="eqRepInp_${{q.id}}" type="text" class="g-input" style="flex:1;min-width:150px;padding:7px 12px;border-radius:999px;" placeholder="Ya likh kar jawab bhejo..." onkeydown="if(event.key==='Enter')empReplyQueryText(${{q.id}})" />
              <button type="button" class="btn btn-primary" onclick="empReplyQueryText(${{q.id}})">Send ↑</button>
            </div>
          </div>
        </div>
      `).join("");
    }}

    function renderEmpTasks() {{
      const st = document.getElementById("empStack");
      const mine = myId ? tasks.filter(t => t.member_id === myId && t.status !== "done") : [];
      const tcEl = document.getElementById("empTaskCnt");
      if (tcEl) tcEl.textContent = mine.length;
      if (!myId) {{
        st.innerHTML = '<div class="glass" style="padding:32px;text-align:center;color:var(--muted);">👆 Upar apna naam select karein taaki sirf aapke kaam aur Sir ki voice recordings dikhein.</div>';
        return;
      }}
      if (!mine.length) {{
        st.innerHTML = '<div class="glass" style="padding:36px;text-align:center;color:var(--muted);">🎉 Aapka abhi koi pending kaam nahi hai!</div>';
        return;
      }}

      st.innerHTML = mine.map(t => {{
        const fSel = empFiles[t.id];
        return `
          <div class="glass task-card">
            <div class="tc-top">
              <div>
                <div class="who-tag"><span>👔 ${{esc(t.assigned_by)}} ne kaam diya</span></div>
                <div class="tc-title">${{esc(t.title)}}</div>
              </div>
              <span class="dl-badge ${{t.is_overdue ? "late" : ""}}">⏰ ${{t.deadline_friendly}}</span>
            </div>

            ${{t.boss_transcript ? `<div style="margin-top:8px;font-size:13.5px;color:#334155;background:rgba(255,255,255,0.6);padding:9px 12px;border-radius:14px;">🗣️ <em>"${{esc(t.boss_transcript)}}"</em></div>` : ""}}

            <div class="voice-strip">
              <div class="vs-row">
                <div style="display:flex;gap:7px;flex-wrap:wrap;">
                  ${{t.boss_voice_id ? `<button class="btn btn-voice" onclick="playUrl('${{API_BASE}}/api/media/${{t.boss_voice_id}}', null, this)">▶️ Sir Ki Original Voice Recording Suno</button>` : `<span style="font-size:12px;color:var(--muted);">Text instruction</span>`}}
                  ${{t.boss_file_id ? `<a class="btn" href="${{API_BASE}}/api/media/${{t.boss_file_id}}" target="_blank">📥 Download File: ${{esc(t.boss_file_name || "Attachment")}}</a>` : ""}}
                </div>
              </div>
              <div style="font-size:12px;color:var(--muted);">Pichla Update: ${{esc(t.eta_note || "Abhi koi reply nahi bheja")}}</div>
            </div>

            <div style="margin-top:10px;display:flex;gap:6px;flex-wrap:wrap;align-items:center;">
              <span style="font-size:11.5px;font-weight:700;color:var(--muted);">⚡ Fast Reply:</span>
              <button type="button" class="fast-chip" onclick="sendFastTaskWord(${{t.id}}, 'Okay Sir, samajh gaya')">👍 Okay, Samajh Gaya</button>
              <button type="button" class="fast-chip" onclick="sendFastTaskWord(${{t.id}}, 'Abhi de raha hoon Sir')">⚡ Abhi De Raha Hoon</button>
              <button type="button" class="fast-chip" onclick="sendFastTaskWord(${{t.id}}, 'Theek hai Sir')">👌 Theek Hai</button>
              <button type="button" class="fast-chip" onclick="sendFastTaskWord(${{t.id}}, '10 minute mein de raha hoon', 'in_progress', 10)">⏳ 10 Min Mein</button>
              <button type="button" class="fast-chip" onclick="sendFastTaskWord(${{t.id}}, 'Kaam chal raha hai Sir')">🔨 Chal Raha Hai</button>
            </div>

            <div class="tc-foot">
              <div style="display:flex;gap:8px;flex-wrap:wrap;width:100%;">
                <button id="recBtn_${{t.id}}" type="button" class="btn btn-primary" style="flex:1.4;padding:11px;" onclick="recordReply(${{t.id}})">
                  🎙️ Bol Ke Sir Ko Update Bhejo
                </button>
                <label class="btn" style="cursor:pointer;">
                  📎 ${{fSel ? esc(fSel.name) : "File Bhejo"}}
                  <input type="file" class="hidden" onchange="attachEmpFile(${{t.id}}, this)" />
                </label>
                <button type="button" class="btn btn-green" style="flex:0.8;padding:11px;" onclick="markTaskDone(${{t.id}})">
                  ✅ Ho Gaya
                </button>
              </div>
            </div>
          </div>
        `;
      }}).join("");
    }}

    function openEmpAlert(al) {{
      const modal = document.getElementById("empModal");
      document.getElementById("emHead").textContent = al.headline;
      document.getElementById("emSub").textContent = al.spoken_text;
      const bv = document.getElementById("emBossVoice");
      bv.innerHTML = ""; bv.classList.add("hidden");

      if (al.voice_media_id) {{
        bv.classList.remove("hidden");
        bv.innerHTML = `<button class="btn btn-voice" onclick="playUrl('${{API_BASE}}/api/media/${{al.voice_media_id}}', null, this)">▶️ Sir Ki Original Voice Recording Suno</button>`;
      }}
      modal.classList.remove("hidden");

      document.getElementById("emClose").onclick = async () => {{
        modal.classList.add("hidden");
        await fetch(API_BASE + "/api/alerts/dismiss", {{ method: "POST", headers: {{"Content-Type":"application/json"}}, body: JSON.stringify({{ alert_id: al.alert_id }}) }});
      }};
      const isQueryAl = al.kind === "new_query" || al.kind === "query_reply";
      const fw = document.getElementById("emFastWords");
      if (fw) {{
        if (isQueryAl && al.task_id < 0) {{
          const qid = Math.abs(al.task_id);
          const aid = esc(al.alert_id);
          fw.innerHTML = `
            <button type="button" class="fast-chip" onclick="sendFastQueryWord(${{qid}}, 'Okay Sir, samajh gaya', '${{aid}}')">👍 Okay, Samajh Gaya</button>
            <button type="button" class="fast-chip" onclick="sendFastQueryWord(${{qid}}, 'Abhi de raha hoon Sir', '${{aid}}')">⚡ Abhi De Raha Hoon</button>
            <button type="button" class="fast-chip" onclick="sendFastQueryWord(${{qid}}, 'Theek hai Sir', '${{aid}}')">👌 Theek Hai</button>
            <button type="button" class="fast-chip" onclick="sendFastQueryWord(${{qid}}, 'Haan Sir', '${{aid}}')">✅ Haan Sir</button>
          `;
        }} else if (al.task_id > 0) {{
          const tid = al.task_id;
          const aid = esc(al.alert_id);
          fw.innerHTML = `
            <button type="button" class="fast-chip" onclick="sendFastTaskWord(${{tid}}, 'Okay Sir, samajh gaya', 'in_progress', 0, '${{aid}}')">👍 Okay, Samajh Gaya</button>
            <button type="button" class="fast-chip" onclick="sendFastTaskWord(${{tid}}, 'Abhi de raha hoon Sir', 'in_progress', 0, '${{aid}}')">⚡ Abhi De Raha Hoon</button>
            <button type="button" class="fast-chip" onclick="sendFastTaskWord(${{tid}}, 'Theek hai Sir', 'in_progress', 0, '${{aid}}')">👌 Theek Hai</button>
            <button type="button" class="fast-chip" onclick="sendFastTaskWord(${{tid}}, '10 minute mein de raha hoon', 'in_progress', 10, '${{aid}}')">⏳ 10 Min Mein</button>
            <button type="button" class="fast-chip" onclick="sendFastTaskWord(${{tid}}, 'Kaam chal raha hai Sir', 'in_progress', 0, '${{aid}}')">🔨 Chal Raha Hai</button>
            <button type="button" class="fast-chip done-chip" onclick="sendFastTaskWord(${{tid}}, 'Ho gaya Sir, bhej diya!', 'done', 0, '${{aid}}')">✅ Ho Gaya</button>
          `;
        }} else {{
          fw.innerHTML = "";
        }}
      }}
      const replyBtn = document.getElementById("emReplyVoice");
      replyBtn.textContent = isQueryAl ? "💬 Query Dekho / Jawab Do" : "🎙️ Bol Ke Sir Ko Update Bhejo";
      replyBtn.onclick = async () => {{
        modal.classList.add("hidden");
        await fetch(API_BASE + "/api/alerts/dismiss", {{ method: "POST", headers: {{"Content-Type":"application/json"}}, body: JSON.stringify({{ alert_id: al.alert_id }}) }});
        if (isQueryAl) showEmpTab("queries");
        else recordReply(al.task_id);
      }};

      // Speak AI introduction, and if Boss sent a real voice recording on new assignment, play Boss's own voice right after!
      speakTts(al.spoken_text, () => {{
        if (al.voice_media_id && al.kind === "new_assignment") {{
          playUrl(API_BASE + "/api/media/" + al.voice_media_id);
        }}
      }});
    }}

    const EMP_UI_VER = "v3.4";
    async function syncEmp() {{
      try {{
        const d = await (await fetch(API_BASE + "/api/bootstrap?role=EMPLOYEE&member_id=" + myId)).json();
        if (d.ui_version && d.ui_version !== EMP_UI_VER) {{ location.reload(); return; }}
        try {{ localStorage.setItem("offline_cache_EMP", JSON.stringify(d)); }} catch {{}}
        try {{ if (window.chrome && window.chrome.webview) window.chrome.webview.postMessage("SYNC_NOW"); }} catch {{}}
        members = d.members || []; tasks = d.tasks || []; queries = d.queries || [];
        document.getElementById("eClk").textContent = "🟢 Live • " + d.now_display + " • 💾 Auto-Saved";

        const me = members.find(m => m.id === myId);
        if (me) {{ myName = me.name; notifyNativeHostMember(myId); }}
        document.getElementById("myNameBadge").textContent = me ? ("👤 " + me.name) : "Apna Naam Chunein";

        document.getElementById("namePills").innerHTML = members.map(m =>
          `<button class="name-pill ${{m.id === myId ? "active" : ""}}" onclick="selectMe(${{m.id}}, '${{esc(m.name)}}')">👤 ${{esc(m.name)}}</button>`
        ).join("");

        if (!rec) renderEmpTasks();
        renderEmpQueries();

        if (myId && d.my_alerts && d.my_alerts.length) {{
          const top = d.my_alerts[0];
          if (!seenAlerts.has(top.alert_id)) {{
            seenAlerts.add(top.alert_id);
            openEmpAlert(top);
          }}
        }}
      }} catch {{
        try {{
          const cached = JSON.parse(localStorage.getItem("offline_cache_EMP") || "null");
          if (cached) {{
            members = cached.members || []; tasks = cached.tasks || []; queries = cached.queries || [];
            document.getElementById("eClk").textContent = "📴 Offline Local Memory Mode";
            const me = members.find(m => m.id === myId);
            if (me) myName = me.name;
            document.getElementById("namePills").innerHTML = members.map(m =>
              `<button class="name-pill ${{m.id === myId ? "active" : ""}}" onclick="selectMe(${{m.id}}, '${{esc(m.name)}}')">👤 ${{esc(m.name)}}</button>`
            ).join("");
            renderEmpTasks(); renderEmpQueries();
          }}
        }} catch {{}}
      }}
    }}

    syncEmp();
    setInterval(syncEmp, 8000);
  </script>
</body>
</html>"""


def main():
    maker = build_boss_or_maker_html("MAKER", "Maker", is_maker=True)
    boss1 = build_boss_or_maker_html("BOSS1", "Boss 1", is_maker=False)
    boss2 = build_boss_or_maker_html("BOSS2", "Boss 2", is_maker=False)
    emp = build_employee_html()

    (PORTABLE_DIR / "1_Maker_Software.html").write_text(maker, encoding="utf-8")
    (PORTABLE_DIR / "2_Boss_1_Software.html").write_text(boss1, encoding="utf-8")
    (PORTABLE_DIR / "3_Boss_2_Software.html").write_text(boss2, encoding="utf-8")
    (PORTABLE_DIR / "4_Employee_Software.html").write_text(emp, encoding="utf-8")

    ui_mjs = (
        "// Auto-generated V3 Calm Live Voice Assistant Apps\n"
        f"export const STYLES_CSS = {LIQUID_CSS!r};\n"
        f"export const MANAGER_HTML = {maker!r};\n"
        f"export const BOSS1_HTML = {boss1!r};\n"
        f"export const BOSS2_HTML = {boss2!r};\n"
        f"export const TEAM_HTML = {emp!r};\n"
    )
    (CF_SRC / "ui.mjs").write_text(ui_mjs, encoding="utf-8")
    print("Generated V3 Live Voice Assistant UI + Portable HTMLs!")


if __name__ == "__main__":
    main()
