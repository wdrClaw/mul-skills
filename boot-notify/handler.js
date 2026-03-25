import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import os from "node:os";

// ---------------------------------------------------------------------------
// 配置 — 从 ~/.openclaw/data/notify.json 读取
// ---------------------------------------------------------------------------

const NOTIFY_CONFIG_PATH = path.join(os.homedir(), ".openclaw", "data", "notify.json");

function loadNotifyConfig() {
  try {
    return JSON.parse(fs.readFileSync(NOTIFY_CONFIG_PATH, "utf-8"));
  } catch (e) {
    console.error(`[boot-notify] 配置加载失败: ${e?.message || e}`);
    return null;
  }
}

// ---------------------------------------------------------------------------
// Session 解析 — 找到最佳的 session 来注入恢复消息
// ---------------------------------------------------------------------------

function resolveActiveSessionKey(agentId, fallbackKey, humanChannel) {
  const sessionsPath = path.join(
    os.homedir(), ".openclaw", "agents", agentId, "sessions", "sessions.json"
  );
  try {
    const data = JSON.parse(fs.readFileSync(sessionsPath, "utf-8"));

    const isRealSession = (k) =>
      !k.includes(":cron:") &&
      !k.includes(":subagent:") &&
      !k.includes(".deleted") &&
      k !== `agent:${agentId}:main`;

    const entries = Object.entries(data).filter(([k]) => isRealSession(k));

    // 优先：匹配配置的 humanChannel target
    if (humanChannel?.target) {
      const targetId = humanChannel.target.replace("channel:", "").replace("direct:", "");
      const exact = entries.find(([k]) => k.includes(targetId));
      if (exact) return exact[0];
    }

    // 其次：最近活跃的消息频道 session
    const messaging = entries
      .filter(([k]) => k.includes(":discord:") || k.includes(":signal:") || k.includes(":telegram:"))
      .sort(([, a], [, b]) => ((b?.updatedAt) || 0) - ((a?.updatedAt) || 0));

    if (messaging.length > 0) return messaging[0][0];

    return fallbackKey;
  } catch {
    return fallbackKey;
  }
}

// ---------------------------------------------------------------------------
// 中断检测 — 找到 abortedLastRun=true 的 session
// ---------------------------------------------------------------------------

function getAbortedSessions(agentId) {
  const sessionsPath = path.join(
    os.homedir(), ".openclaw", "agents", agentId, "sessions", "sessions.json"
  );
  try {
    const data = JSON.parse(fs.readFileSync(sessionsPath, "utf-8"));

    return Object.entries(data)
      .filter(([k, v]) =>
        v &&
        v.abortedLastRun === true &&
        !k.includes(":cron:") &&
        !k.includes(":subagent:")
      )
      .sort(([, a], [, b]) => ((b?.updatedAt) || 0) - ((a?.updatedAt) || 0))
      .slice(0, 3)
      .map(([k, v]) => ({
        sessionKey: k,
        updatedAt: v.updatedAt,
        channel: v.channel || "unknown",
      }));
  } catch {
    return [];
  }
}

// ---------------------------------------------------------------------------
// 读取 TODO.md — 获取未完成任务
// ---------------------------------------------------------------------------

function readTodoTasks(workspace) {
  const todoPath = path.join(workspace, "TODO.md");
  try {
    const content = fs.readFileSync(todoPath, "utf-8");
    const tasks = [];

    // 提取未完成的 checkbox 行
    for (const line of content.split("\n")) {
      const match = line.match(/^[-*]\s*\[\s*\]\s+(.+)/);
      if (match) {
        tasks.push(match[1].trim());
      }
    }

    return tasks.slice(0, 10); // 最多10条
  } catch {
    return [];
  }
}

// ---------------------------------------------------------------------------
// 构建通知消息
// ---------------------------------------------------------------------------

function buildHumanMessage(agent, abortedSessions, tasks) {
  const lines = [];

  // 标题
  lines.push(`━━━━━━━━━━━━━━━━━━━━`);
  lines.push(`🦞 **ただいま！戻りました～**`);
  lines.push(`━━━━━━━━━━━━━━━━━━━━`);

  // 中断警告
  if (abortedSessions.length > 0) {
    lines.push(``);
    lines.push(`⚡ **前回の作業が中断されました**`);
    for (const s of abortedSessions) {
      const when = s.updatedAt ? new Date(s.updatedAt).toLocaleString("ja-JP", { timeZone: "Asia/Tokyo" }) : "不明";
      lines.push(`　　中断: ${when}`);
    }
  }

  // 待办任务
  if (tasks.length > 0) {
    lines.push(``);
    lines.push(`📋 **やることリスト：**`);
    for (const t of tasks.slice(0, 5)) {
      lines.push(`　▸ ${t}`);
    }
    if (tasks.length > 5) {
      lines.push(`　... 他 ${tasks.length - 5} 件`);
    }
  } else {
    lines.push(``);
    lines.push(`✨ **タスクなし — いつでも準備OK！**`);
  }

  lines.push(``);
  lines.push(`よろしくお願いします 🙇`);

  return lines.join("\n");
}

function buildAgentWakeupMessage(agent, abortedSessions, tasks) {
  const lines = ["SYSTEM: Gateway 刚重启完成。"];
  lines.push("");

  if (abortedSessions.length > 0) {
    lines.push("## ⚠️ 上次对话被中断");
    lines.push("Gateway 重启时你正在运行，上一轮对话未完成。检查是否有未完成的操作需要清理。");
    for (const s of abortedSessions) {
      const when = s.updatedAt ? new Date(s.updatedAt).toISOString() : "未知时间";
      lines.push(`  中断时间: ${when} (${s.channel})`);
    }
    lines.push("");
  }

  if (tasks.length > 0) {
    lines.push("## 📋 TODO.md 未完成任务:");
    for (const t of tasks) {
      lines.push(`- ${t}`);
    }
    lines.push("");
  }

  lines.push("## 请执行:");
  lines.push("1. 读 TODO.md 获取完整任务列表");
  lines.push("2. 在 ai管理 频道告诉老板你回来了，正在继续什么任务");
  lines.push("3. 继续未完成的工作");

  return lines.join("\n");
}

// ---------------------------------------------------------------------------
// 发送消息
// ---------------------------------------------------------------------------

function sendHumanNotification(humanChannel, text) {
  try {
    const args = ["message", "send", "--channel", humanChannel.type, "--target", humanChannel.target, "--message", text];
    if (humanChannel.accountId) {
      args.push("--account", humanChannel.accountId);
    }
    execFileSync(
      "openclaw",
      args,
      { timeout: 15000, encoding: "utf-8", stdio: ["pipe", "pipe", "pipe"] }
    );
  } catch (e) {
    console.error(`[boot-notify] 通知发送失败: ${e?.message || e}`);
  }
}

function sendSessionWakeup(sessionKey, message) {
  try {
    const params = JSON.stringify({ sessionKey, message, idempotencyKey: `boot-notify-${Date.now()}` });
    execFileSync(
      "openclaw",
      ["gateway", "call", "chat.send", "--params", params, "--json"],
      { timeout: 15000, encoding: "utf-8", stdio: ["pipe", "pipe", "pipe"] }
    );
  } catch (e) {
    console.error(`[boot-notify] Session 注入失败: ${e?.message || e}`);
  }
}

// ---------------------------------------------------------------------------
// 主入口
// ---------------------------------------------------------------------------

export default async function handler(event) {
  if (event.type !== "gateway" || event.action !== "startup") return;

  const config = loadNotifyConfig();
  if (!config) return;

  const agents = config.bootNotify?.agents ?? [];
  if (agents.length === 0) {
    console.log("[boot-notify] 未配置 agent，跳过");
    return;
  }

  // 等待频道完全初始化
  await new Promise(r => setTimeout(r, 5000));

  for (const agent of agents) {
    try {
      const abortedSessions = getAbortedSessions(agent.id);
      const tasks = readTodoTasks(agent.workspace || path.join(os.homedir(), "ai-factory", "workspace"));

      console.log(`[boot-notify] ${agent.name}: ${abortedSessions.length} 个中断 session, ${tasks.length} 个待办任务`);

      // 1) 通知老板
      const humanMsg = buildHumanMessage(agent, abortedSessions, tasks);
      sendHumanNotification(agent.humanChannel, humanMsg);

      // 2) 注入 agent session（有任务或有中断时）
      if (abortedSessions.length > 0 || tasks.length > 0) {
        const sessionKey = resolveActiveSessionKey(agent.id, agent.fallbackSessionKey, agent.humanChannel);
        const agentMsg = buildAgentWakeupMessage(agent, abortedSessions, tasks);
        sendSessionWakeup(sessionKey, agentMsg);
        console.log(`[boot-notify] 已唤醒 ${agent.name} (session: ${sessionKey.slice(0, 50)})`);
      }
    } catch (e) {
      console.error(`[boot-notify] ${agent.id} 处理失败: ${e?.message || e}`);
    }
  }
}
