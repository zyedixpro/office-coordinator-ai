import { GoogleGenAI } from "@google/genai/web";
import { MANAGER_HTML, TEAM_HTML, BOSS1_HTML, BOSS2_HTML, STYLES_CSS } from "./ui.mjs";
import { formatClock, formatFriendlyDeadline, isWithinOfficeHours, parseIsoLocalMinute } from "./time-ist.mjs";
import { loadMediaStream, saveMediaBase64 } from "./media-store.mjs";
import { computeDeadlineStageTransitions, matchMemberPhonetically, normalizeRoleKey } from "./alerts-engine.mjs";
import {
  analyzeEmployeeVoiceReply,
  analyzeExecutiveCommand,
  synthesizeHumanVoice,
  transcribeQueryVoice,
} from "./ai-engine.mjs";
import { ensureSchema, getGeminiKey, getPublicSettings, getRawSetting, maskApiKey } from "./schema.mjs";

const CORS_HEADERS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type, Authorization",
};

function jsonResp(obj, status = 200) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
      ...CORS_HEADERS,
    },
  });
}

function serializeTask(row, membersById, nowMs) {
  const m = row.member_id ? membersById.get(row.member_id) : null;
  return {
    ...row,
    member_name: m ? m.name : "Unassigned",
    member_color: m ? m.avatar_color : "#6366F1",
    is_overdue: row.status !== "done" && row.deadline_ms <= nowMs,
    deadline_friendly: formatFriendlyDeadline(row.deadline_ms, nowMs),
    eta_friendly: row.eta_ms ? formatFriendlyDeadline(row.eta_ms, nowMs) : "",
  };
}

async function logConversation(db, { actor, role = "", kind = "chat", userText = "", assistantText = "", voiceMediaId = "" }) {
  try {
    await db
      .prepare(
        `INSERT INTO conversations_v3 (actor, role, kind, user_text, assistant_text, voice_media_id, created_at_ms)
         VALUES (?, ?, ?, ?, ?, ?, ?)`
      )
      .bind(actor || "Office", role, kind, String(userText || "").slice(0, 1200), String(assistantText || "").slice(0, 1200), voiceMediaId || "", Date.now())
      .run();
  } catch {}
}

async function createTargetedAlert(db, { taskId, targetType, targetMemberId = 0, targetRole = "", kind, headline, spokenText, voiceMediaId = "", memberName = "" }) {
  const now = Date.now();
  const id = `al_${taskId}_${kind}_${now}`;
  await db
    .prepare(
      `INSERT INTO targeted_alerts (
        id, task_id, target_type, target_member_id, target_role, kind,
        headline, spoken_text, voice_media_id, member_name, dismissed, created_at_ms
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?)`
    )
    .bind(id, taskId, targetType, targetMemberId, targetRole, kind, headline, spokenText, voiceMediaId, memberName, now)
    .run();
  return id;
}

async function evaluateSmartDeadlines(db, env) {
  await ensureSchema(db);
  const settings = await getPublicSettings(db, env);
  const nowMs = Date.now();

  if (settings.enforce_office_hours && !isWithinOfficeHours(nowMs, settings.office_start, settings.office_end)) {
    return;
  }

  const mRes = await db.prepare("SELECT * FROM members").all();
  const membersById = new Map((mRes.results || []).map((m) => [m.id, m]));
  const activeRes = await db.prepare("SELECT * FROM tasks_v3 WHERE status != 'done'").all();

  for (const row of activeRes.results || []) {
    const m = row.member_id ? membersById.get(row.member_id) : null;
    const { updatedStages, alertsToEmit } = computeDeadlineStageTransitions(row, m ? m.name : "Team", nowMs);
    for (const alertSpec of alertsToEmit) {
      await createTargetedAlert(db, alertSpec);
    }
    if (updatedStages) {
      await db.prepare("UPDATE tasks_v3 SET notified_stages = ? WHERE id = ?").bind(updatedStages, row.id).run();
    }
  }
}

export default {
  async fetch(request, env) {
    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: CORS_HEADERS });
    }

    const url = new URL(request.url);
    const path = url.pathname;
    const method = request.method;

    try {
      if (method === "GET" && path === "/") return new Response(MANAGER_HTML, { headers: { "Content-Type": "text/html; charset=utf-8" } });
      if (method === "GET" && path === "/team") return new Response(TEAM_HTML, { headers: { "Content-Type": "text/html; charset=utf-8" } });
      if (method === "GET" && (path === "/boss" || path === "/boss1")) return new Response(BOSS1_HTML, { headers: { "Content-Type": "text/html; charset=utf-8" } });
      if (method === "GET" && path === "/boss2") return new Response(BOSS2_HTML, { headers: { "Content-Type": "text/html; charset=utf-8" } });
      if (method === "GET" && path === "/static/styles.css") return new Response(STYLES_CSS, { headers: { "Content-Type": "text/css; charset=utf-8" } });
      if (method === "GET" && path === "/api/health") return jsonResp({ ok: true, service: "office-coordinator-ai", version: "3.4.0" });

      await ensureSchema(env.DB);

      // Stream recorded voice notes & document attachments
      const mediaMatch = /^\/api\/media\/([A-Za-z0-9_-]+)$/.exec(path);
      if (method === "GET" && mediaMatch) {
        const media = await loadMediaStream(env.DB, mediaMatch[1]);
        if (!media) return new Response("Not found", { status: 404, headers: CORS_HEADERS });
        const headers = {
          "Content-Type": media.mimeType,
          "Cache-Control": "public, max-age=86400",
          ...CORS_HEADERS,
        };
        if (media.filename && !media.mimeType.startsWith("audio/")) {
          headers["Content-Disposition"] = `attachment; filename="${media.filename.replace(/"/g, "")}"`;
        }
        return new Response(media.bytes, { headers });
      }

      // Role-scoped bootstrap payload
      if (method === "GET" && path === "/api/bootstrap") {
        await evaluateSmartDeadlines(env.DB, env);
        const nowMs = Date.now();
        const roleParam = normalizeRoleKey(url.searchParams.get("role") || "MAKER");
        const memberIdParam = Number(url.searchParams.get("member_id") || 0);

        const settings = await getPublicSettings(env.DB, env);
        const inHours = settings.enforce_office_hours ? isWithinOfficeHours(nowMs, settings.office_start, settings.office_end) : true;

        const members = (await env.DB.prepare("SELECT * FROM members ORDER BY id ASC").all()).results || [];
        const membersById = new Map(members.map((m) => [m.id, m]));

        const rawTasks = (await env.DB.prepare("SELECT * FROM tasks_v3 ORDER BY CASE WHEN status='done' THEN 1 ELSE 0 END, deadline_ms ASC").all()).results || [];
        const tasks = rawTasks.map((r) => serializeTask(r, membersById, nowMs));

        const rawQueries = (
          await env.DB.prepare("SELECT * FROM queries_v3 ORDER BY CASE WHEN status='open' THEN 0 ELSE 1 END, created_at_ms DESC LIMIT 80").all()
        ).results || [];
        const queries = rawQueries.map((q) => ({
          ...q,
          created_friendly: formatFriendlyDeadline(q.created_at_ms, nowMs),
          replied_friendly: q.replied_at_ms ? formatFriendlyDeadline(q.replied_at_ms, nowMs) : "",
        }));

        const rawConvs = (await env.DB.prepare("SELECT * FROM conversations_v3 ORDER BY created_at_ms DESC LIMIT 150").all()).results || [];
        const conversations = rawConvs.map((c) => ({ ...c, time_friendly: formatFriendlyDeadline(c.created_at_ms, nowMs) }));

        let myAlerts = [];
        if (roleParam === "EMPLOYEE") {
          if (memberIdParam > 0) {
            myAlerts = (
              await env.DB
                .prepare("SELECT * FROM targeted_alerts WHERE dismissed = 0 AND target_type = 'EMPLOYEE' AND target_member_id = ? ORDER BY created_at_ms DESC LIMIT 3")
                .bind(memberIdParam)
                .all()
            ).results || [];
          }
        } else {
          myAlerts = (
            await env.DB
              .prepare("SELECT * FROM targeted_alerts WHERE dismissed = 0 AND target_type = 'ROLE' AND target_role = ? ORDER BY created_at_ms DESC LIMIT 3")
              .bind(roleParam)
              .all()
          ).results || [];
        }

        return jsonResp({
          ui_version: "v3.4",
          now_display: formatClock(nowMs),
          in_office_hours: inHours,
          settings,
          members,
          tasks,
          queries,
          conversations,
          my_alerts: myAlerts.map((a) => ({ ...a, alert_id: a.id })),
          live_alerts: myAlerts.map((a) => ({ ...a, alert_id: a.id, reason: a.kind, is_overdue: a.kind === "boss_ask_permission" })),
        });
      }

      if (method === "POST" && path === "/api/alerts/dismiss") {
        const body = await request.json();
        if (body.alert_id) {
          await env.DB.prepare("UPDATE targeted_alerts SET dismissed = 1 WHERE id = ?").bind(body.alert_id).run();
        }
        return jsonResp({ ok: true });
      }

      if (method === "POST" && path === "/api/tts") {
        const body = await request.json();
        const apiKey = await getGeminiKey(env.DB, env);
        if (!apiKey) return jsonResp({ ok: false, error: "missing_gemini_key" }, 400);
        const voice = body.voice || (await getRawSetting(env.DB, "gemini_voice")) || "Sulafat";
        const audio = await synthesizeHumanVoice(apiKey, body.text, voice);
        return jsonResp({ ok: true, ...audio });
      }

      if (method === "POST" && path === "/api/gemini-key") {
        const body = await request.json();
        const key = String(body.api_key || "").trim();
        const ai = new GoogleGenAI({ apiKey: key, apiVersion: "v1beta" });
        await ai.interactions.create({ model: "gemini-3.5-flash-lite", store: false, input: "Say OK", generation_config: { thinking_level: "minimal" } });
        await env.DB.prepare("INSERT OR REPLACE INTO settings (key, value) VALUES ('gemini_api_key', ?)").bind(key).run();
        return jsonResp({ ok: true, has_gemini_key: true, gemini_key_masked: maskApiKey(key) });
      }

      if (method === "POST" && path === "/api/settings") {
        const body = await request.json();
        const stmts = [];
        for (const [k, v] of Object.entries(body)) {
          if (k === "gemini_api_key") continue;
          stmts.push(env.DB.prepare("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)").bind(k, String(v)));
        }
        if (stmts.length) await env.DB.batch(stmts);
        return jsonResp({ ok: true });
      }

      if (method === "POST" && path === "/api/members") {
        const body = await request.json();
        const colors = ["#4F46E5", "#0EA5E9", "#10B981", "#F59E0B", "#EC4899", "#8B5CF6"];
        const cnt = (await env.DB.prepare("SELECT COUNT(*) as c FROM members").first())?.c || 0;
        const res = await env.DB
          .prepare("INSERT INTO members (name, role, phone, avatar_color, created_at_ms) VALUES (?, ?, ?, ?, ?)")
          .bind(String(body.name || "").trim(), String(body.role || "").trim(), String(body.phone || "").trim(), colors[cnt % colors.length], Date.now())
          .run();
        const member = await env.DB.prepare("SELECT * FROM members WHERE id = ?").bind(res.meta.last_row_id).first();
        return jsonResp({ ok: true, member });
      }

      const delMemberMatch = /^\/api\/members\/(\d+)$/.exec(path);
      if (method === "DELETE" && delMemberMatch) {
        await env.DB.prepare("DELETE FROM members WHERE id = ?").bind(Number(delMemberMatch[1])).run();
        return jsonResp({ ok: true });
      }

      // Live Executive / Coordinator Voice Assistant
      if (method === "POST" && path === "/api/assistant") {
        const body = await request.json();
        const apiKey = await getGeminiKey(env.DB, env);
        if (!apiKey) return jsonResp({ ok: false, error: "Gemini API Key not configured yet. Open Team & Voice tab to add your key." }, 400);

        const nowMs = Date.now();
        const senderLabel = body.sender_label || "Boss 1";
        const senderRoleKey = normalizeRoleKey(senderLabel);

        const members = (await env.DB.prepare("SELECT * FROM members ORDER BY id ASC").all()).results || [];
        const membersById = new Map(members.map((m) => [m.id, m]));
        const rawTasks = (await env.DB.prepare("SELECT * FROM tasks_v3 ORDER BY deadline_ms ASC").all()).results || [];
        const tasks = rawTasks.map((r) => serializeTask(r, membersById, nowMs));

        const decision = await analyzeExecutiveCommand({
          apiKey,
          text: body.text,
          audioBase64: body.audio_base64,
          audioMime: body.audio_mime,
          senderRole: senderLabel,
          pendingCheckTaskId: body.pending_check_task_id || 0,
          members,
          tasks,
          hasAttachedFile: Boolean(body.file_base64),
          attachedFileName: body.file_name || "",
          nowMs,
        });

        if (body.pending_alert_id) {
          await env.DB.prepare("UPDATE targeted_alerts SET dismissed = 1 WHERE id = ?").bind(body.pending_alert_id).run();
        }

        let createdTask = null;

        if (decision.intent === "assign_task") {
          let member = matchMemberPhonetically(members, decision.assignee_name);
          if (!member && decision.assignee_name) {
            const colors = ["#4F46E5", "#0EA5E9", "#10B981", "#F59E0B", "#EC4899", "#8B5CF6"];
            const ins = await env.DB
              .prepare("INSERT INTO members (name, role, phone, avatar_color, created_at_ms) VALUES (?, 'Team', '', ?, ?)")
              .bind(decision.assignee_name.trim(), colors[members.length % colors.length], nowMs)
              .run();
            member = await env.DB.prepare("SELECT * FROM members WHERE id = ?").bind(ins.meta.last_row_id).first();
            membersById.set(member.id, member);
          } else if (!member && members.length > 0) {
            member = members[0];
          }

          const voiceId = body.audio_base64 ? await saveMediaBase64(env.DB, body.audio_base64, body.audio_mime || "audio/webm", "boss_voice.webm") : "";
          const fileId = body.file_base64 ? await saveMediaBase64(env.DB, body.file_base64, body.file_mime || "application/octet-stream", body.file_name || "attachment") : "";
          const dlMs = decision.deadline_ist ? parseIsoLocalMinute(decision.deadline_ist, nowMs) : nowMs + 2 * 3600000;
          const title = (decision.task_title || decision.user_transcript || "New Office Task").trim();

          const insT = await env.DB
            .prepare(
              `INSERT INTO tasks_v3 (
                title, assigned_by, member_id, status, deadline_ms, eta_note,
                boss_voice_id, boss_transcript, boss_file_id, boss_file_name, notified_stages, created_at_ms
              ) VALUES (?, ?, ?, 'pending', ?, 'Assigned', ?, ?, ?, ?, '["emp_assigned"]', ?)`
            )
            .bind(title, senderLabel, member ? member.id : null, dlMs, voiceId, decision.user_transcript || title, fileId, body.file_name || "", nowMs)
            .run();

          const tid = insT.meta.last_row_id;
          const row = await env.DB.prepare("SELECT * FROM tasks_v3 WHERE id = ?").bind(tid).first();
          createdTask = serializeTask(row, membersById, nowMs);

          if (member) {
            await createTargetedAlert(env.DB, {
              taskId: tid,
              targetType: "EMPLOYEE",
              targetMemberId: member.id,
              kind: "new_assignment",
              headline: `🎙️ ${senderLabel} Assigned: ${title}`,
              spokenText: `${member.name}, ${senderLabel} assigned a new task: ${title}. Deadline is ${createdTask.deadline_friendly}.`,
              voiceMediaId: voiceId,
              memberName: member.name,
            });
          }
        } else if (decision.intent === "ask_query") {
          let member = matchMemberPhonetically(members, decision.assignee_name) || members[0] || null;
          const qVoiceId = body.audio_base64 ? await saveMediaBase64(env.DB, body.audio_base64, body.audio_mime || "audio/webm", "boss_query.webm") : "";
          const qText = (decision.user_transcript || decision.task_title || body.text || "Query").trim();
          const toLabel = member ? member.name : "Team";

          const insQ = await env.DB
            .prepare(
              `INSERT INTO queries_v3 (
                from_type, from_role, from_member_id, from_label,
                to_type, to_role, to_member_id, to_label,
                question_text, question_voice_id, status, created_at_ms
              ) VALUES ('ROLE', ?, 0, ?, 'EMPLOYEE', '', ?, ?, ?, ?, 'open', ?)`
            )
            .bind(senderRoleKey, senderLabel, member ? member.id : 0, toLabel, qText, qVoiceId, nowMs)
            .run();

          const qid = insQ.meta.last_row_id;
          if (member) {
            await createTargetedAlert(env.DB, {
              taskId: -qid,
              targetType: "EMPLOYEE",
              targetMemberId: member.id,
              kind: "new_query",
              headline: `💬 ${senderLabel} Query: ${qText.slice(0, 60)}`,
              spokenText: `${member.name}, ${senderLabel} sent a query: ${qText}`,
              voiceMediaId: qVoiceId,
              memberName: member.name,
            });
          }
        } else if (decision.intent === "ping_employee") {
          let targetTask = decision.target_task_id ? tasks.find((t) => t.id === Number(decision.target_task_id)) : null;
          if (!targetTask && decision.assignee_name) {
            const low = decision.assignee_name.toLowerCase();
            targetTask = tasks.find((t) => t.status !== "done" && t.member_name.toLowerCase().includes(low));
          }
          if (!targetTask && body.pending_check_task_id) {
            targetTask = tasks.find((t) => t.id === Number(body.pending_check_task_id));
          }

          if (targetTask && targetTask.member_id) {
            const pingVoiceId = body.audio_base64 ? await saveMediaBase64(env.DB, body.audio_base64, body.audio_mime || "audio/webm", "boss_ping.webm") : "";
            await env.DB.prepare("UPDATE tasks_v3 SET eta_note = ? WHERE id = ?").bind(`${senderLabel} requested a live status update...`, targetTask.id).run();

            await createTargetedAlert(env.DB, {
              taskId: targetTask.id,
              targetType: "EMPLOYEE",
              targetMemberId: targetTask.member_id,
              kind: "boss_ping",
              headline: `🗣️ ${senderLabel} Asking Progress: "${targetTask.title}"`,
              spokenText: `${targetTask.member_name}, ${senderLabel} is checking progress on ${targetTask.title}. Reply via 1-tap Fast Words or Voice.`,
              voiceMediaId: pingVoiceId,
              memberName: targetTask.member_name,
            });
          }
        } else if (decision.intent === "update_task") {
          let targetTask = decision.target_task_id ? tasks.find((t) => t.id === Number(decision.target_task_id)) : null;
          if (!targetTask && decision.assignee_name) {
            const low = decision.assignee_name.toLowerCase();
            targetTask = tasks.find((t) => t.status !== "done" && t.member_name.toLowerCase().includes(low));
          }
          if (!targetTask && body.pending_check_task_id) {
            targetTask = tasks.find((t) => t.id === Number(body.pending_check_task_id));
          }
          if (targetTask) {
            const st = decision.new_status || "done";
            await env.DB
              .prepare("UPDATE tasks_v3 SET status = ?, eta_note = ?, completed_at_ms = ? WHERE id = ?")
              .bind(st, decision.eta_note || (st === "done" ? "Completed" : "Updated"), st === "done" ? nowMs : 0, targetTask.id)
              .run();
          }
        }

        await logConversation(env.DB, {
          actor: senderLabel,
          role: senderRoleKey,
          kind: decision.intent || "assistant",
          userText: decision.user_transcript || body.text || "(Voice command)",
          assistantText: decision.display_reply || "",
          voiceMediaId: createdTask ? createdTask.boss_voice_id : "",
        });

        return jsonResp({
          ok: true,
          intent: decision.intent,
          user_transcript: decision.user_transcript,
          display_reply: decision.display_reply,
          spoken_reply: decision.spoken_reply,
          created_task: createdTask,
        });
      }

      const pingMatch = /^\/api\/tasks\/(\d+)\/ping$/.exec(path);
      if (method === "POST" && pingMatch) {
        const tid = Number(pingMatch[1]);
        const body = await request.json();
        const sender = body.sender_label || "Boss";
        const row = await env.DB.prepare("SELECT * FROM tasks_v3 WHERE id = ?").bind(tid).first();
        if (!row) return jsonResp({ error: "Not found" }, 404);
        const m = row.member_id ? await env.DB.prepare("SELECT * FROM members WHERE id = ?").bind(row.member_id).first() : null;
        const mName = m ? m.name : "Team";

        await env.DB.prepare("UPDATE tasks_v3 SET eta_note = ? WHERE id = ?").bind(`${sender} requested status (${formatClock(Date.now())})`, tid).run();
        if (m) {
          await createTargetedAlert(env.DB, {
            taskId: tid,
            targetType: "EMPLOYEE",
            targetMemberId: m.id,
            kind: "boss_ping",
            headline: `🗣️ ${sender} Asking Progress: "${row.title}"`,
            spokenText: `${mName}, ${sender} is checking how much of ${row.title} is completed.`,
            memberName: mName,
          });
        }
        return jsonResp({ ok: true, spoken_reply: `Checked in with ${mName} regarding ${row.title}.` });
      }

      const empReplyMatch = /^\/api\/tasks\/(\d+)\/employee-reply$/.exec(path);
      if (method === "POST" && empReplyMatch) {
        const tid = Number(empReplyMatch[1]);
        const body = await request.json();
        const nowMs = Date.now();
        const row = await env.DB.prepare("SELECT * FROM tasks_v3 WHERE id = ?").bind(tid).first();
        if (!row) return jsonResp({ error: "Not found" }, 404);

        const m = row.member_id ? await env.DB.prepare("SELECT * FROM members WHERE id = ?").bind(row.member_id).first() : null;
        const empName = body.actor || (m ? m.name : "Employee");
        const apiKey = await getGeminiKey(env.DB, env);

        const empVoiceId = body.audio_base64
          ? await saveMediaBase64(env.DB, body.audio_base64, body.audio_mime || "audio/webm", "employee_reply.webm")
          : row.emp_voice_id;
        const empFileId = body.file_base64
          ? await saveMediaBase64(env.DB, body.file_base64, body.file_mime || "application/octet-stream", body.file_name || "completed_file")
          : row.emp_file_id;
        const empFileName = body.file_name || row.emp_file_name;

        let newStatus = body.status || row.status;
        let etaMs = row.eta_ms;
        let transcript = body.text || "";
        let summaryForBoss = body.eta_note || "";
        let spokenForBoss = "";

        if (body.fast_reply && body.text) {
          transcript = String(body.text).trim();
          if (Number(body.eta_add_mins) > 0) etaMs = nowMs + Number(body.eta_add_mins) * 60000;
          summaryForBoss = `${empName}: ${transcript}`;
          spokenForBoss = `${empName} replied on ${row.title}: ${transcript}`;
        } else if ((body.audio_base64 || body.text) && apiKey) {
          const parsed = await analyzeEmployeeVoiceReply({
            apiKey,
            text: body.text,
            audioBase64: body.audio_base64,
            audioMime: body.audio_mime,
            taskTitle: row.title,
            employeeName: empName,
            nowMs,
          });
          transcript = parsed.transcript || transcript;
          if (!body.status && parsed.status) newStatus = parsed.status;
          if (parsed.new_eta_ist) etaMs = parseIsoLocalMinute(parsed.new_eta_ist, nowMs);
          summaryForBoss = parsed.summary_for_boss || `${empName}: ${transcript}`;
          spokenForBoss = parsed.spoken_for_boss || `${empName} replied: ${transcript}`;
        } else {
          summaryForBoss = newStatus === "done" ? `${empName}: Completed` : (summaryForBoss || `${empName} sent an update`);
          spokenForBoss = `${empName} updated ${row.title}.`;
        }

        await env.DB
          .prepare(
            `UPDATE tasks_v3 SET
              status = ?, eta_ms = ?, eta_note = ?,
              emp_voice_id = ?, emp_transcript = ?, emp_file_id = ?, emp_file_name = ?,
              completed_at_ms = ?
            WHERE id = ?`
          )
          .bind(newStatus, etaMs, summaryForBoss, empVoiceId, transcript || summaryForBoss, empFileId, empFileName, newStatus === "done" ? nowMs : 0, tid)
          .run();

        await env.DB.prepare("UPDATE targeted_alerts SET dismissed = 1 WHERE task_id = ? AND target_type = 'EMPLOYEE'").bind(tid).run();

        const bossRole = normalizeRoleKey(row.assigned_by || "Boss 1");
        await createTargetedAlert(env.DB, {
          taskId: tid,
          targetType: "ROLE",
          targetRole: bossRole,
          kind: "employee_replied",
          headline: `🎙️ ${summaryForBoss}`,
          spokenText: spokenForBoss,
          voiceMediaId: body.audio_base64 ? empVoiceId : "",
          memberName: empName,
        });

        await logConversation(env.DB, {
          actor: empName,
          role: "EMPLOYEE",
          kind: "task_reply",
          userText: transcript || summaryForBoss,
          assistantText: `Task: ${row.title} (${newStatus})`,
          voiceMediaId: body.audio_base64 ? empVoiceId : "",
        });

        return jsonResp({ ok: true, summary: summaryForBoss });
      }

      const delTaskMatch = /^\/api\/tasks\/(\d+)$/.exec(path);
      if (method === "DELETE" && delTaskMatch) {
        const tid = Number(delTaskMatch[1]);
        await env.DB.batch([
          env.DB.prepare("DELETE FROM tasks_v3 WHERE id = ?").bind(tid),
          env.DB.prepare("UPDATE targeted_alerts SET dismissed = 1 WHERE task_id = ?").bind(tid),
        ]);
        return jsonResp({ ok: true });
      }

      // Separate Two-Way Queries API (Isolated from Task Deadlines)
      if (method === "POST" && path === "/api/queries") {
        const body = await request.json();
        const nowMs = Date.now();
        const apiKey = await getGeminiKey(env.DB, env);
        const members = (await env.DB.prepare("SELECT * FROM members ORDER BY id ASC").all()).results || [];

        const fromType = (body.from_type || "ROLE").toUpperCase();
        const fromRole = normalizeRoleKey(body.from_role || "BOSS1");
        const fromMemberId = Number(body.from_member_id || 0);
        const fromLabel = String(body.from_label || "Office").trim();

        let toType = (body.to_type || (fromType === "EMPLOYEE" ? "ROLE" : "EMPLOYEE")).toUpperCase();
        let toRole = toType === "ROLE" ? normalizeRoleKey(body.to_role || "BOSS1") : "";
        let toMemberId = Number(body.to_member_id || 0);
        let toLabel = String(body.to_label || "").trim();

        const voiceId = body.audio_base64
          ? await saveMediaBase64(env.DB, body.audio_base64, body.audio_mime || "audio/webm", "query_voice.webm")
          : "";

        let questionText = String(body.text || "").trim();
        if (body.audio_base64 && apiKey) {
          const parsed = await transcribeQueryVoice({
            apiKey,
            audioBase64: body.audio_base64,
            audioMime: body.audio_mime,
            members,
            needTargetDetection: toType === "EMPLOYEE" && toMemberId <= 0,
          });
          if (!questionText && parsed.transcript) questionText = parsed.transcript;
          if (toType === "EMPLOYEE" && toMemberId <= 0 && parsed.detected_member) {
            const found = matchMemberPhonetically(members, parsed.detected_member);
            if (found) {
              toMemberId = found.id;
              toLabel = found.name;
            }
          }
        }
        if (!questionText) questionText = "Voice Query";

        if (toType === "EMPLOYEE") {
          let m = members.find((x) => x.id === toMemberId) || members[0];
          if (m) {
            toMemberId = m.id;
            toLabel = m.name;
          } else {
            toLabel = toLabel || "Team";
          }
        } else if (!toLabel) {
          toLabel = toRole === "BOSS2" ? "Boss 2" : (toRole === "MAKER" ? "Maker" : "Boss 1");
        }

        const ins = await env.DB
          .prepare(
            `INSERT INTO queries_v3 (
              from_type, from_role, from_member_id, from_label,
              to_type, to_role, to_member_id, to_label,
              question_text, question_voice_id, status, created_at_ms
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'open', ?)`
          )
          .bind(fromType, fromRole, fromMemberId, fromLabel, toType, toRole, toMemberId, toLabel, questionText, voiceId, nowMs)
          .run();

        const qid = ins.meta.last_row_id;

        if (toType === "EMPLOYEE" && toMemberId > 0) {
          await createTargetedAlert(env.DB, {
            taskId: -qid,
            targetType: "EMPLOYEE",
            targetMemberId: toMemberId,
            kind: "new_query",
            headline: `💬 ${fromLabel} Query: ${questionText.slice(0, 58)}`,
            spokenText: `${toLabel}, ${fromLabel} sent a query: ${questionText}`,
            voiceMediaId: voiceId,
            memberName: toLabel,
          });
        } else if (toType === "ROLE") {
          await createTargetedAlert(env.DB, {
            taskId: -qid,
            targetType: "ROLE",
            targetRole: toRole,
            kind: "new_query",
            headline: `💬 ${fromLabel} Query: ${questionText.slice(0, 58)}`,
            spokenText: `${fromLabel} asked a query: ${questionText}`,
            voiceMediaId: voiceId,
            memberName: fromLabel,
          });
        }

        await logConversation(env.DB, {
          actor: fromLabel,
          role: fromRole,
          kind: "query_ask",
          userText: questionText,
          assistantText: `Query -> ${toLabel}`,
          voiceMediaId: voiceId,
        });

        return jsonResp({ ok: true, query_id: qid, question_text: questionText, to_label: toLabel });
      }

      const replyQueryMatch = /^\/api\/queries\/(\d+)\/reply$/.exec(path);
      if (method === "POST" && replyQueryMatch) {
        const qid = Number(replyQueryMatch[1]);
        const body = await request.json();
        const nowMs = Date.now();
        const row = await env.DB.prepare("SELECT * FROM queries_v3 WHERE id = ?").bind(qid).first();
        if (!row) return jsonResp({ error: "Query not found" }, 404);

        const apiKey = await getGeminiKey(env.DB, env);
        const replyBy = String(body.reply_by || "Office").trim();
        const replyVoiceId = body.audio_base64
          ? await saveMediaBase64(env.DB, body.audio_base64, body.audio_mime || "audio/webm", "query_reply.webm")
          : row.reply_voice_id;

        let replyText = String(body.text || "").trim();
        if (body.audio_base64 && apiKey && !replyText) {
          const parsed = await transcribeQueryVoice({ apiKey, audioBase64: body.audio_base64, audioMime: body.audio_mime });
          replyText = parsed.transcript || "";
        }
        if (!replyText) replyText = "Voice Reply";

        await env.DB
          .prepare("UPDATE queries_v3 SET reply_text = ?, reply_voice_id = ?, reply_by = ?, status = 'answered', replied_at_ms = ? WHERE id = ?")
          .bind(replyText, replyVoiceId, replyBy, nowMs, qid)
          .run();

        await env.DB.prepare("UPDATE targeted_alerts SET dismissed = 1 WHERE task_id = ?").bind(-qid).run();

        if (row.from_type === "EMPLOYEE" && row.from_member_id > 0) {
          await createTargetedAlert(env.DB, {
            taskId: -qid,
            targetType: "EMPLOYEE",
            targetMemberId: row.from_member_id,
            kind: "query_reply",
            headline: `💬 ${replyBy} Replied: ${replyText.slice(0, 58)}`,
            spokenText: `${row.from_label}, ${replyBy} answered your query: ${replyText}`,
            voiceMediaId: body.audio_base64 ? replyVoiceId : "",
            memberName: row.from_label,
          });
        } else if (row.from_type === "ROLE" && row.from_role) {
          await createTargetedAlert(env.DB, {
            taskId: -qid,
            targetType: "ROLE",
            targetRole: row.from_role,
            kind: "query_reply",
            headline: `💬 ${replyBy} Replied: ${replyText.slice(0, 58)}`,
            spokenText: `${replyBy} answered your query: ${replyText}`,
            voiceMediaId: body.audio_base64 ? replyVoiceId : "",
            memberName: replyBy,
          });
        }

        await logConversation(env.DB, {
          actor: replyBy,
          role: "",
          kind: "query_reply",
          userText: replyText,
          assistantText: `Reply to ${row.from_label}: ${row.question_text}`,
          voiceMediaId: body.audio_base64 ? replyVoiceId : "",
        });

        return jsonResp({ ok: true, reply_text: replyText });
      }

      const delQueryMatch = /^\/api\/queries\/(\d+)$/.exec(path);
      if (method === "DELETE" && delQueryMatch) {
        const qid = Number(delQueryMatch[1]);
        await env.DB.batch([
          env.DB.prepare("DELETE FROM queries_v3 WHERE id = ?").bind(qid),
          env.DB.prepare("UPDATE targeted_alerts SET dismissed = 1 WHERE task_id = ?").bind(-qid),
        ]);
        return jsonResp({ ok: true });
      }

      return new Response("Not Found", { status: 404, headers: CORS_HEADERS });
    } catch (err) {
      console.error(JSON.stringify({ event: "worker_error", path, error: String(err) }));
      return jsonResp({ ok: false, error: String(err) }, 500);
    }
  },

  async scheduled(controller, env, ctx) {
    ctx.waitUntil(evaluateSmartDeadlines(env.DB, env));
  },
};
