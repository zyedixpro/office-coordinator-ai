/**
 * Zero-Spam Role-Scoped Deadline & Roster Matching Engine
 *
 * Ensures executives are NEVER spammed with intermediate notifications:
 *  - Stage 1 (`emp_assigned`): Fires once ONLY to the assigned team member with original executive voice note.
 *  - Stage 2 (`emp_near_15m`): Fires once ONLY to the assigned team member 15 minutes prior to deadline.
 *  - Stage 3 (`boss_deadline_ask`): Fires once ONLY to the assigning executive role (`BOSS1`, `BOSS2`, `MAKER`)
 *    when a task reaches its deadline incomplete, asking permission before pinging the assignee.
 */

export function normalizeRoleKey(roleLabel = "Boss 1") {
  const cleaned = String(roleLabel || "Boss 1").toUpperCase().replace(/\s+/g, "");
  if (cleaned === "BOSS" || cleaned === "EXECUTIVE1") return "BOSS1";
  if (cleaned === "EXECUTIVE2") return "BOSS2";
  if (cleaned === "COORDINATOR" || cleaned === "MANAGER") return "MAKER";
  return cleaned || "BOSS1";
}

export function matchMemberPhonetically(members, spokenName) {
  if (!spokenName || !Array.isArray(members) || members.length === 0) return null;
  const target = String(spokenName).trim().toLowerCase();
  if (!target) return null;

  // 1. Exact case-insensitive match
  const exact = members.find((m) => m.name.toLowerCase() === target);
  if (exact) return exact;

  // 2. Normalised phonetic match (strips aspirates h/a differences like Karthik <-> Kartik)
  const phoneticNorm = (s) => s.toLowerCase().replace(/th/g, "t").replace(/kh/g, "k").replace(/aa/g, "a").replace(/[^a-z0-9]/g, "");
  const normTarget = phoneticNorm(target);
  const phMatch = members.find((m) => phoneticNorm(m.name) === normTarget);
  if (phMatch) return phMatch;

  // 3. Prefix match (>= 3 chars)
  if (target.length >= 3) {
    const pref = members.find((m) => m.name.toLowerCase().startsWith(target.slice(0, 3)));
    if (pref) return pref;
  }
  return null;
}

export function computeDeadlineStageTransitions(taskRow, memberName, nowMs) {
  if (!taskRow || taskRow.status === "done") return { updatedStages: null, alertsToEmit: [] };

  let stages = [];
  try {
    stages = JSON.parse(taskRow.notified_stages || "[]");
    if (!Array.isArray(stages)) stages = [];
  } catch {
    stages = [];
  }

  const minsLeft = (taskRow.deadline_ms - nowMs) / 60000;
  const mName = memberName || "Team";
  const alertsToEmit = [];
  let changed = false;

  // Stage 1: 15-minute gentle reminder strictly to the assigned employee
  if (minsLeft <= 15 && minsLeft > 0 && !stages.includes("emp_near_15m") && taskRow.member_id) {
    stages.push("emp_near_15m");
    changed = true;
    alertsToEmit.push({
      taskId: taskRow.id,
      targetType: "EMPLOYEE",
      targetMemberId: taskRow.member_id,
      targetRole: "",
      kind: "near_deadline",
      headline: `⏰ 15 Min Remaining: ${taskRow.title}`,
      spokenText: `${mName}, ${taskRow.assigned_by || "Boss"} assigned "${taskRow.title}" — 15 minutes left until deadline. Please share a quick voice or 1-tap update.`,
      voiceMediaId: taskRow.boss_voice_id || "",
      memberName: mName,
    });
  }

  // Stage 2: At/past deadline -> ask ONLY the assigning executive once for permission to check in
  if (minsLeft <= 0 && !stages.includes("boss_deadline_ask")) {
    stages.push("boss_deadline_ask");
    changed = true;
    alertsToEmit.push({
      taskId: taskRow.id,
      targetType: "ROLE",
      targetRole: normalizeRoleKey(taskRow.assigned_by || "Boss 1"),
      targetMemberId: 0,
      kind: "boss_ask_permission",
      headline: `🕒 Deadline Reached: ${mName} — ${taskRow.title}`,
      spokenText: `Boss, aapne ${mName} ko ${taskRow.title} ka kaam diya tha, time ho gaya hai. Poochun ki kitna ho gaya, hua ya nahi?`,
      voiceMediaId: "",
      memberName: mName,
    });
  }

  return {
    updatedStages: changed ? JSON.stringify(stages) : null,
    alertsToEmit,
  };
}
