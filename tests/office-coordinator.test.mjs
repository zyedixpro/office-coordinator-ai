import test from "node:test";
import assert from "node:assert/strict";

import {
  formatClock,
  formatFriendlyDeadline,
  isWithinOfficeHours,
  localToEpochMs,
  parseHHMM,
  parseIsoLocalMinute,
  toIsoLocalMinute,
} from "../src/time-ist.mjs";
import { base64ToUint8Array, splitBase64IntoChunks } from "../src/media-store.mjs";
import {
  computeDeadlineStageTransitions,
  matchMemberPhonetically,
  normalizeRoleKey,
} from "../src/alerts-engine.mjs";
import { cleanForVerbatimTts, extractInteractionText } from "../src/ai-engine.mjs";

test("parseHHMM parses valid HH:MM and falls back safely on malformed input", () => {
  assert.deepEqual(parseHHMM("10:30"), { h: 10, m: 30 });
  assert.deepEqual(parseHHMM("21:00"), { h: 21, m: 0 });
  assert.deepEqual(parseHHMM("invalid", 9, 15), { h: 9, m: 15 });
  assert.deepEqual(parseHHMM("99:99", 10, 0), { h: 10, m: 0 });
});

test("isWithinOfficeHours enforces 10:00-21:00 active window accurately", () => {
  const noon = localToEpochMs(2026, 11, 26, 12, 30);
  const earlyMorning = localToEpochMs(2026, 11, 26, 8, 15);
  const lateNight = localToEpochMs(2026, 11, 26, 22, 10);

  assert.equal(isWithinOfficeHours(noon, "10:00", "21:00"), true);
  assert.equal(isWithinOfficeHours(earlyMorning, "10:00", "21:00"), false);
  assert.equal(isWithinOfficeHours(lateNight, "10:00", "21:00"), false);
});

test("ISO minute round-trip & friendly deadline formatting preserve local clock", () => {
  const now = localToEpochMs(2026, 11, 26, 14, 0);
  const targetToday = localToEpochMs(2026, 11, 26, 16, 45);
  const targetTomorrow = localToEpochMs(2026, 11, 27, 11, 0);

  const iso = toIsoLocalMinute(targetToday);
  assert.equal(iso, "2026-12-26T16:45");
  assert.equal(parseIsoLocalMinute(iso, now), targetToday);
  assert.equal(formatClock(targetToday), "4:45 PM");
  assert.equal(formatFriendlyDeadline(targetToday, now), "Today 4:45 PM");
  assert.equal(formatFriendlyDeadline(targetTomorrow, now), "Tomorrow 11:00 AM");
});

test("splitBase64IntoChunks and base64ToUint8Array reassemble binary payloads losslessly", () => {
  const original = new Uint8Array(1024);
  for (let i = 0; i < original.length; i++) original[i] = i % 256;

  let bin = "";
  for (const b of original) bin += String.fromCharCode(b);
  const b64 = btoa(bin);

  const chunks = splitBase64IntoChunks(b64, 250);
  assert.ok(chunks.length >= 5);
  const reassembled = base64ToUint8Array(chunks.join(""));
  assert.deepEqual(Array.from(reassembled), Array.from(original));
});

test("matchMemberPhonetically resolves exact, phonetic transliteration, and prefix matches", () => {
  const roster = [
    { id: 1, name: "Rahul" },
    { id: 2, name: "Kartik" },
    { id: 3, name: "Priya" },
  ];

  assert.equal(matchMemberPhonetically(roster, "rahul")?.id, 1);
  assert.equal(matchMemberPhonetically(roster, "Karthik")?.id, 2);
  assert.equal(matchMemberPhonetically(roster, "Priyanka")?.id, 3);
  assert.equal(matchMemberPhonetically(roster, "Zara"), null);
});

test("computeDeadlineStageTransitions enforces zero-spam idempotent stage transitions", () => {
  const now = 1_800_000_000_000;

  // 1. 45 minutes left -> zero alerts
  const farTask = {
    id: 10,
    title: "Prepare Proforma Invoice",
    assigned_by: "Boss 1",
    member_id: 2,
    status: "pending",
    deadline_ms: now + 45 * 60000,
    notified_stages: '["emp_assigned"]',
  };
  const r1 = computeDeadlineStageTransitions(farTask, "Kartik", now);
  assert.equal(r1.updatedStages, null);
  assert.equal(r1.alertsToEmit.length, 0);

  // 2. 12 minutes left -> fires 15m reminder ONLY to EMPLOYEE once
  const nearTask = { ...farTask, deadline_ms: now + 12 * 60000 };
  const r2 = computeDeadlineStageTransitions(nearTask, "Kartik", now);
  assert.equal(r2.alertsToEmit.length, 1);
  assert.equal(r2.alertsToEmit[0].targetType, "EMPLOYEE");
  assert.equal(r2.alertsToEmit[0].targetMemberId, 2);
  assert.equal(r2.alertsToEmit[0].kind, "near_deadline");

  // Re-evaluating with updatedStages -> idempotent (zero duplicate spam!)
  const r2Repeat = computeDeadlineStageTransitions({ ...nearTask, notified_stages: r2.updatedStages }, "Kartik", now);
  assert.equal(r2Repeat.alertsToEmit.length, 0);

  // 3. Past deadline -> asks ONLY the assigning executive role once
  const dueTask = { ...nearTask, deadline_ms: now - 60000, notified_stages: r2.updatedStages };
  const r3 = computeDeadlineStageTransitions(dueTask, "Kartik", now);
  assert.equal(r3.alertsToEmit.length, 1);
  assert.equal(r3.alertsToEmit[0].targetType, "ROLE");
  assert.equal(r3.alertsToEmit[0].targetRole, "BOSS1");
  assert.equal(r3.alertsToEmit[0].kind, "boss_ask_permission");

  // Re-evaluating overdue task -> zero repeated nagging to executive!
  const r3Repeat = computeDeadlineStageTransitions({ ...dueTask, notified_stages: r3.updatedStages }, "Kartik", now + 300000);
  assert.equal(r3Repeat.alertsToEmit.length, 0);
});

test("normalizeRoleKey normalizes executive and coordinator role labels", () => {
  assert.equal(normalizeRoleKey("Boss 1"), "BOSS1");
  assert.equal(normalizeRoleKey("Boss 2"), "BOSS2");
  assert.equal(normalizeRoleKey("Coordinator"), "MAKER");
  assert.equal(normalizeRoleKey("Maker"), "MAKER");
});

test("cleanForVerbatimTts strips markdown and emojis cleanly for speech synthesis", () => {
  const cleaned = cleanForVerbatimTts("🎙️ **Boss**, Rahul's `Proforma Invoice` is *ready*! ✅");
  assert.equal(cleaned, "Boss, Rahul's Proforma Invoice is ready!");
});

test("extractInteractionText reads both output_text and nested model_output steps", () => {
  assert.equal(extractInteractionText({ output_text: '{"ok":true}' }), '{"ok":true}');
  assert.equal(
    extractInteractionText({
      steps: [{ type: "model_output", content: [{ type: "text", text: "Hello " }, { type: "text", text: "Team" }] }],
    }),
    "Hello Team"
  );
});
