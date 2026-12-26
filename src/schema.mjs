/**
 * Self-Healing Cloudflare D1 SQLite Schema & Configuration Helpers
 */

export async function ensureSchema(db) {
  await db.batch([
    db.prepare(`CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL)`),
    db.prepare(`CREATE TABLE IF NOT EXISTS members (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT NOT NULL,
      role TEXT DEFAULT '',
      phone TEXT DEFAULT '',
      ntfy_topic TEXT DEFAULT '',
      avatar_color TEXT DEFAULT '#6366F1',
      created_at_ms INTEGER NOT NULL
    )`),
    db.prepare(`CREATE TABLE IF NOT EXISTS media_chunks (
      media_id TEXT NOT NULL,
      chunk_idx INTEGER NOT NULL,
      mime_type TEXT NOT NULL,
      filename TEXT DEFAULT '',
      data_b64 TEXT NOT NULL,
      created_at_ms INTEGER NOT NULL,
      PRIMARY KEY (media_id, chunk_idx)
    )`),
    db.prepare(`CREATE TABLE IF NOT EXISTS tasks_v3 (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      title TEXT NOT NULL,
      assigned_by TEXT DEFAULT 'Boss 1',
      member_id INTEGER,
      status TEXT DEFAULT 'pending',
      deadline_ms INTEGER NOT NULL,
      eta_ms INTEGER DEFAULT 0,
      eta_note TEXT DEFAULT '',
      boss_voice_id TEXT DEFAULT '',
      boss_transcript TEXT DEFAULT '',
      boss_file_id TEXT DEFAULT '',
      boss_file_name TEXT DEFAULT '',
      emp_voice_id TEXT DEFAULT '',
      emp_transcript TEXT DEFAULT '',
      emp_file_id TEXT DEFAULT '',
      emp_file_name TEXT DEFAULT '',
      notified_stages TEXT DEFAULT '[]',
      created_at_ms INTEGER NOT NULL,
      completed_at_ms INTEGER DEFAULT 0
    )`),
    db.prepare(`CREATE TABLE IF NOT EXISTS targeted_alerts (
      id TEXT PRIMARY KEY,
      task_id INTEGER NOT NULL,
      target_type TEXT NOT NULL,
      target_member_id INTEGER DEFAULT 0,
      target_role TEXT DEFAULT '',
      kind TEXT NOT NULL,
      headline TEXT NOT NULL,
      spoken_text TEXT NOT NULL,
      voice_media_id TEXT DEFAULT '',
      member_name TEXT DEFAULT '',
      dismissed INTEGER DEFAULT 0,
      created_at_ms INTEGER NOT NULL
    )`),
    db.prepare(`CREATE TABLE IF NOT EXISTS queries_v3 (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      from_type TEXT NOT NULL,
      from_role TEXT DEFAULT '',
      from_member_id INTEGER DEFAULT 0,
      from_label TEXT NOT NULL,
      to_type TEXT NOT NULL,
      to_role TEXT DEFAULT '',
      to_member_id INTEGER DEFAULT 0,
      to_label TEXT NOT NULL,
      question_text TEXT NOT NULL,
      question_voice_id TEXT DEFAULT '',
      reply_text TEXT DEFAULT '',
      reply_voice_id TEXT DEFAULT '',
      reply_by TEXT DEFAULT '',
      status TEXT DEFAULT 'open',
      created_at_ms INTEGER NOT NULL,
      replied_at_ms INTEGER DEFAULT 0
    )`),
    db.prepare(`CREATE TABLE IF NOT EXISTS conversations_v3 (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      actor TEXT NOT NULL,
      role TEXT DEFAULT '',
      kind TEXT NOT NULL,
      user_text TEXT NOT NULL,
      assistant_text TEXT DEFAULT '',
      voice_media_id TEXT DEFAULT '',
      created_at_ms INTEGER NOT NULL
    )`),
  ]);

  const seeded = await db.prepare("SELECT value FROM settings WHERE key = 'seeded_v3'").first();
  if (!seeded) {
    await db.batch([
      db.prepare("INSERT OR IGNORE INTO settings (key, value) VALUES ('office_start', '10:00')"),
      db.prepare("INSERT OR IGNORE INTO settings (key, value) VALUES ('office_end', '21:00')"),
      db.prepare("INSERT OR IGNORE INTO settings (key, value) VALUES ('enforce_office_hours', 'true')"),
      db.prepare("INSERT OR IGNORE INTO settings (key, value) VALUES ('gemini_voice', 'Sulafat')"),
      db.prepare("INSERT OR REPLACE INTO settings (key, value) VALUES ('seeded_v3', 'true')"),
    ]);

    const existingM = await db.prepare("SELECT COUNT(*) as c FROM members").first();
    if (!existingM || existingM.c === 0) {
      const now = Date.now();
      await db.batch([
        db.prepare("INSERT INTO members (name, role, phone, avatar_color, created_at_ms) VALUES ('Alex', 'Coordinator', '', '#4F46E5', ?)").bind(now),
        db.prepare("INSERT INTO members (name, role, phone, avatar_color, created_at_ms) VALUES ('Rahul', 'Operations', '', '#0EA5E9', ?)").bind(now),
        db.prepare("INSERT INTO members (name, role, phone, avatar_color, created_at_ms) VALUES ('Kartik', 'Design & Docs', '', '#10B981', ?)").bind(now),
        db.prepare("INSERT INTO members (name, role, phone, avatar_color, created_at_ms) VALUES ('Priya', 'Finance', '', '#EC4899', ?)").bind(now),
      ]);
    }
  }
}

export async function getRawSetting(db, key) {
  const row = await db.prepare("SELECT value FROM settings WHERE key = ?").bind(key).first();
  return row ? row.value : "";
}

export async function getGeminiKey(db, env) {
  if (env && env.GEMINI_API_KEY) return env.GEMINI_API_KEY;
  return await getRawSetting(db, "gemini_api_key");
}

export function maskApiKey(key) {
  if (!key || key.length < 10) return "";
  return `${key.slice(0, 6)}••••••${key.slice(-4)}`;
}

export async function getPublicSettings(db, env) {
  const { results } = await db.prepare("SELECT key, value FROM settings").all();
  const map = {};
  for (const r of results || []) map[r.key] = r.value;
  const gKey = (env && env.GEMINI_API_KEY) || map.gemini_api_key || "";
  return {
    office_start: map.office_start || "10:00",
    office_end: map.office_end || "21:00",
    enforce_office_hours: (map.enforce_office_hours || "true") === "true",
    gemini_voice: map.gemini_voice || "Sulafat",
    has_gemini_key: Boolean(gKey),
    gemini_key_masked: maskApiKey(gKey),
  };
}
