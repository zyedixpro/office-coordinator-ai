import { GoogleGenAI } from "@google/genai/web";
import { formatClock, toIsoLocalMinute } from "./time-ist.mjs";

export function cleanForVerbatimTts(raw) {
  return String(raw || "")
    .replace(/\*\*/g, "")
    .replace(/[*_~`#>]/g, "")
    .replace(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}\uFE00-\uFE0F\u200D]/gu, "")
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, 900);
}

export function extractInteractionText(interaction) {
  if (!interaction) return "";
  if (interaction.output_text) return interaction.output_text;
  const parts = [];
  for (const step of interaction.steps || []) {
    if (step.type === "model_output") {
      for (const c of step.content || []) {
        if (c.type === "text" && c.text) parts.push(c.text);
      }
    }
  }
  return parts.join("");
}

export async function synthesizeHumanVoice(apiKey, rawText, voiceName = "Sulafat") {
  if (!apiKey) return null;
  const cleanText = cleanForVerbatimTts(rawText);
  if (!cleanText) return null;

  const ai = new GoogleGenAI({ apiKey, apiVersion: "v1beta" });
  const modelsToTry = ["gemini-3.8-flash-lite-tts", "gemini-3.8-flash-tts"];
  let lastErr = null;

  for (const model of modelsToTry) {
    try {
      const resp = await ai.interactions.create({
        model,
        store: false,
        input: [
          {
            type: "text",
            text: cleanText,
            annotations: [{ type: "speech_metadata", style: "warm, natural, polite office coordinator" }],
          },
        ],
        response_modalities: ["audio"],
        generation_config: { speech_config: [{ voice: voiceName || "Sulafat" }] },
      });

      if (resp.output_audio && resp.output_audio.data) {
        return { audio_base64: resp.output_audio.data, mime_type: resp.output_audio.mime_type || "audio/wav" };
      }
      for (const step of resp.steps || []) {
        if (step.type !== "model_output") continue;
        for (const item of step.content || []) {
          if (item.type === "audio" && item.data) {
            return { audio_base64: item.data, mime_type: item.mime_type || "audio/wav" };
          }
        }
      }
    } catch (err) {
      lastErr = err;
    }
  }
  throw lastErr || new Error("TTS synthesis failed");
}

export async function analyzeExecutiveCommand({
  apiKey,
  text,
  audioBase64,
  audioMime,
  senderRole,
  pendingCheckTaskId,
  members,
  tasks,
  hasAttachedFile,
  attachedFileName,
  nowMs,
}) {
  const ai = new GoogleGenAI({ apiKey, apiVersion: "v1beta" });
  const nowStr = `${toIsoLocalMinute(nowMs).replace("T", " ")} (${formatClock(nowMs)})`;
  const memberNames = members.map((m) => m.name);
  const tasksCtx = tasks.map((t) => ({
    id: t.id,
    title: t.title,
    assignee: t.member_name,
    assigned_by: t.assigned_by,
    status: t.status,
    deadline: t.deadline_friendly,
    latest_update: t.eta_note || "Awaiting update",
  }));

  const pendingHint = pendingCheckTaskId
    ? `IMPORTANT CONTEXT: You just asked the Executive about Task ID ${pendingCheckTaskId} ("Shall I check progress?"). If the user says "Yes", "Haan pooch lo", "Ask them", set intent="ping_employee" and target_task_id=${pendingCheckTaskId}.`
    : "";

  const sys = `You are a sharp, accurate, multilingual Live Office Coordinator for ${senderRole}.
Current Local Time: ${nowStr}
Known Team Roster: ${JSON.stringify(memberNames)}
Active/Recent Tasks: ${JSON.stringify(tasksCtx)}
${hasAttachedFile ? `User attached file: "${attachedFileName}".` : ""}
${pendingHint}

Listen to the user's voice recording or text (English, Hindi, or Hinglish) and return ONLY a valid JSON object:
{
  "intent": "assign_task" | "ask_query" | "ping_employee" | "update_task" | "status_query" | "dismiss_check",
  "user_transcript": "exact clean transcript of what was spoken",
  "assignee_name": "Exact name of the person addressed (match closest from Known Team Roster phonetically, or capitalize new name)",
  "task_title": "Clear accurate task summary (or query question text if intent is ask_query)",
  "deadline_ist": "YYYY-MM-DDTHH:MM in 24h local time (default +2 hours from Current Local Time if unspecified)",
  "target_task_id": 0,
  "new_status": "in_progress" | "done" | "stuck",
  "eta_note": "short update note if update_task",
  "display_reply": "Concise clear confirmation or status answer",
  "spoken_reply": "Natural warm spoken reply (1-2 short sentences, NO emojis, NO markdown)"
}`;

  const inputBlocks = [];
  if (audioBase64) {
    inputBlocks.push({ type: "audio", mime_type: (audioMime || "audio/webm").split(";")[0], data: audioBase64 });
    inputBlocks.push({ type: "text", text: text || "Transcribe accurately and return ONLY the JSON object." });
  } else {
    inputBlocks.push({ type: "text", text: text || "Give team status summary" });
  }

  const resp = await ai.interactions.create({
    model: "gemini-3.5-flash-lite",
    store: false,
    system_instruction: sys,
    input: inputBlocks,
    generation_config: { thinking_level: "minimal" },
  });

  const raw = extractInteractionText(resp).trim();
  const match = raw.match(/\{[\s\S]*\}/);
  if (!match) {
    return {
      intent: "status_query",
      user_transcript: text || "",
      display_reply: raw || "Ready for your command.",
      spoken_reply: cleanForVerbatimTts(raw) || "Ready for your command.",
    };
  }
  return JSON.parse(match[0]);
}

export async function analyzeEmployeeVoiceReply({ apiKey, text, audioBase64, audioMime, taskTitle, employeeName, nowMs }) {
  const ai = new GoogleGenAI({ apiKey, apiVersion: "v1beta" });
  const nowStr = toIsoLocalMinute(nowMs).replace("T", " ");
  const sys = `You are an Office Coordinator processing ${employeeName}'s reply on task "${taskTitle}" at ${nowStr}.
Return ONLY valid JSON:
{
  "transcript": "exact clean transcript of what ${employeeName} said",
  "status": "done" | "in_progress" | "stuck",
  "new_eta_ist": "YYYY-MM-DDTHH:MM in 24h local time if they promised a new ETA, else empty string",
  "summary_for_boss": "${employeeName}: <concise 1-line update>",
  "spoken_for_boss": "${employeeName} sent an update on ${taskTitle}: <natural spoken summary without emojis>"
}`;

  const inputBlocks = [];
  if (audioBase64) {
    inputBlocks.push({ type: "audio", mime_type: (audioMime || "audio/webm").split(";")[0], data: audioBase64 });
    inputBlocks.push({ type: "text", text: text || "Transcribe and extract JSON." });
  } else {
    inputBlocks.push({ type: "text", text: text || "Work in progress" });
  }

  const resp = await ai.interactions.create({
    model: "gemini-3.5-flash-lite",
    store: false,
    system_instruction: sys,
    input: inputBlocks,
    generation_config: { thinking_level: "minimal" },
  });

  const raw = extractInteractionText(resp).trim();
  const match = raw.match(/\{[\s\S]*\}/);
  if (!match) {
    return {
      transcript: text || "Voice update submitted",
      status: "in_progress",
      new_eta_ist: "",
      summary_for_boss: `${employeeName}: ${text || "Voice update submitted"}`,
      spoken_for_boss: `${employeeName} sent a voice update on ${taskTitle}.`,
    };
  }
  return JSON.parse(match[0]);
}

export async function transcribeQueryVoice({ apiKey, audioBase64, audioMime, members = [], needTargetDetection = false }) {
  if (!audioBase64 || !apiKey) return { transcript: "", detected_member: "" };
  const ai = new GoogleGenAI({ apiKey, apiVersion: "v1beta" });
  const names = members.map((m) => m.name);
  const sys = `Transcribe the user's office query/reply voice note accurately.
${needTargetDetection ? `Known Team Roster: ${JSON.stringify(names)}. If a person's name is addressed, extract closest match into detected_member, else "".` : ""}
Return ONLY valid JSON:
{
  "transcript": "exact clean transcript",
  "detected_member": ""
}`;

  const resp = await ai.interactions.create({
    model: "gemini-3.5-flash-lite",
    store: false,
    system_instruction: sys,
    input: [
      { type: "audio", mime_type: (audioMime || "audio/webm").split(";")[0], data: audioBase64 },
      { type: "text", text: "Transcribe accurately and return ONLY JSON." },
    ],
    generation_config: { thinking_level: "minimal" },
  });
  const raw = extractInteractionText(resp).trim();
  const m = raw.match(/\{[\s\S]*\}/);
  if (!m) return { transcript: raw || "Voice query", detected_member: "" };
  try {
    return JSON.parse(m[0]);
  } catch {
    return { transcript: raw || "Voice query", detected_member: "" };
  }
}
