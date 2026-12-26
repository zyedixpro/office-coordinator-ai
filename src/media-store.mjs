/**
 * Edge SQLite (Cloudflare D1) Sub-MB Chunked Binary Media Store
 *
 * Splits Opus voice notes (.webm) and document attachments (PDF/XLSX/PNG up to ~4.5 MB)
 * into deterministic 350 KB base64 rows well below D1's 1 MB single-row limit,
 * reassembling byte-accurate binary streams on GET /api/media/:id.
 */

export const CHUNK_SIZE_B64 = 350000;

export function splitBase64IntoChunks(b64Data, chunkSize = CHUNK_SIZE_B64) {
  if (!b64Data || typeof b64Data !== "string") return [];
  const chunks = [];
  for (let pos = 0; pos < b64Data.length; pos += chunkSize) {
    chunks.push(b64Data.slice(pos, pos + chunkSize));
  }
  return chunks;
}

export function base64ToUint8Array(b64) {
  const bin = atob(b64);
  const arr = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
  return arr;
}

export async function saveMediaBase64(db, b64Data, mimeType = "application/octet-stream", filename = "") {
  const chunks = splitBase64IntoChunks(b64Data);
  if (!chunks.length) return "";
  const mediaId = `m_${Date.now()}_${crypto.randomUUID().slice(0, 8)}`;
  const now = Date.now();
  const stmts = chunks.map((chunk, idx) =>
    db
      .prepare(
        "INSERT INTO media_chunks (media_id, chunk_idx, mime_type, filename, data_b64, created_at_ms) VALUES (?, ?, ?, ?, ?, ?)"
      )
      .bind(mediaId, idx, mimeType || "application/octet-stream", filename || "", chunk, now)
  );
  await db.batch(stmts);
  return mediaId;
}

export async function loadMediaStream(db, mediaId) {
  const rows =
    (
      await db
        .prepare("SELECT mime_type, filename, data_b64 FROM media_chunks WHERE media_id = ? ORDER BY chunk_idx ASC")
        .bind(mediaId)
        .all()
    ).results || [];
  if (!rows.length) return null;
  const fullB64 = rows.map((r) => r.data_b64).join("");
  return {
    bytes: base64ToUint8Array(fullB64),
    mimeType: rows[0].mime_type || "application/octet-stream",
    filename: rows[0].filename || "",
  };
}
