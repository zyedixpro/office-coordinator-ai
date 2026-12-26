/**
 * Timezone-aware Office Hours & Human-Friendly Scheduling Utilities
 * Default offset: Asia/Kolkata (+05:30 / 330 minutes), configurable per deployment.
 */

export const DEFAULT_TZ_OFFSET_MS = 5.5 * 60 * 60 * 1000;

export function toLocalParts(epochMs, tzOffsetMs = DEFAULT_TZ_OFFSET_MS) {
  const d = new Date(epochMs + tzOffsetMs);
  return {
    year: d.getUTCFullYear(),
    month: d.getUTCMonth(),
    day: d.getUTCDate(),
    hour: d.getUTCHours(),
    minute: d.getUTCMinutes(),
    dateKey: `${d.getUTCFullYear()}-${String(d.getUTCMonth() + 1).padStart(2, "0")}-${String(d.getUTCDate()).padStart(2, "0")}`,
  };
}

export function localToEpochMs(year, month, day, hour, minute, tzOffsetMs = DEFAULT_TZ_OFFSET_MS) {
  return Date.UTC(year, month, day, hour, minute, 0, 0) - tzOffsetMs;
}

export function parseHHMM(str, fallbackH = 10, fallbackM = 0) {
  if (!str || typeof str !== "string" || !str.includes(":")) {
    return { h: fallbackH, m: fallbackM };
  }
  const [hs, ms] = str.split(":");
  const h = Number.parseInt(hs, 10);
  const m = Number.parseInt(ms, 10);
  if (Number.isNaN(h) || Number.isNaN(m) || h < 0 || h > 23 || m < 0 || m > 59) {
    return { h: fallbackH, m: fallbackM };
  }
  return { h, m };
}

export function isWithinOfficeHours(epochMs, startStr = "10:00", endStr = "21:00", tzOffsetMs = DEFAULT_TZ_OFFSET_MS) {
  const p = toLocalParts(epochMs, tzOffsetMs);
  const curMins = p.hour * 60 + p.minute;
  const s = parseHHMM(startStr, 10, 0);
  const e = parseHHMM(endStr, 21, 0);
  const startMins = s.h * 60 + s.m;
  const endMins = e.h * 60 + e.m;
  if (startMins <= endMins) return curMins >= startMins && curMins <= endMins;
  return curMins >= startMins || curMins <= endMins;
}

export function formatClock(epochMs, tzOffsetMs = DEFAULT_TZ_OFFSET_MS) {
  const p = toLocalParts(epochMs, tzOffsetMs);
  const ampm = p.hour >= 12 ? "PM" : "AM";
  const h12 = p.hour % 12 || 12;
  return `${h12}:${String(p.minute).padStart(2, "0")} ${ampm}`;
}

export function formatFriendlyDeadline(epochMs, nowMs = Date.now(), tzOffsetMs = DEFAULT_TZ_OFFSET_MS) {
  if (!epochMs) return "Unscheduled";
  const p = toLocalParts(epochMs, tzOffsetMs);
  const n = toLocalParts(nowMs, tzOffsetMs);
  const tmr = toLocalParts(nowMs + 86400000, tzOffsetMs);
  const timeStr = formatClock(epochMs, tzOffsetMs);
  const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  if (p.dateKey === n.dateKey) return `Today ${timeStr}`;
  if (p.dateKey === tmr.dateKey) return `Tomorrow ${timeStr}`;
  return `${p.day} ${months[p.month]}, ${timeStr}`;
}

export function toIsoLocalMinute(epochMs, tzOffsetMs = DEFAULT_TZ_OFFSET_MS) {
  const p = toLocalParts(epochMs, tzOffsetMs);
  return `${p.year}-${String(p.month + 1).padStart(2, "0")}-${String(p.day).padStart(2, "0")}T${String(p.hour).padStart(2, "0")}:${String(p.minute).padStart(2, "0")}`;
}

export function parseIsoLocalMinute(localStr, fallbackNowMs = Date.now(), tzOffsetMs = DEFAULT_TZ_OFFSET_MS) {
  const m = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/.exec(String(localStr || "").trim());
  if (!m) return fallbackNowMs + 2 * 3600000;
  return localToEpochMs(Number(m[1]), Number(m[2]) - 1, Number(m[3]), Number(m[4]), Number(m[5]), tzOffsetMs);
}
