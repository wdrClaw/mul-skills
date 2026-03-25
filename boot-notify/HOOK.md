---
name: boot-notify
description: "Gateway 启动时自动检测中断的 session，通知老板 agent 已上线，并向 agent 注入恢复消息继续未完成的任务。"
metadata:
  {
    "openclaw": {
      "emoji": "🔄",
      "events": ["gateway:startup"],
      "requires": {}
    }
  }
---

# Boot Notify Hook

Gateway 启动时自动触发（`gateway:startup` 事件）。

## 功能

1. **检测中断的 session** — 读取 sessions.json，找到 `abortedLastRun=true` 的会话
2. **读取 TODO.md** — 获取当前未完成的任务列表
3. **通知老板** — 在 Discord 频道发送上线通知（包含中断信息和任务摘要）
4. **注入 agent 恢复消息** — 向 agent session 发送结构化恢复指令，让 agent 自动继续工作

## 安全

- 零外部网络请求
- 零文件写入（只读 sessions.json + TODO.md）
- 零依赖（纯 Node.js 内置模块）
- 所有子进程调用使用 execFileSync + 参数数组（防 shell 注入）
- 所有子进程有超时保护（10s/15s）
- 每个 agent 独立 try/catch，互不影响

## 配置

在 `~/.openclaw/data/notify.json` 中配置：

```json
{
  "bootNotify": {
    "agents": [
      {
        "id": "main",
        "name": "大波龙",
        "workspace": "/Users/miniwdr/ai-factory/workspace",
        "fallbackSessionKey": "agent:main:discord:channel:1477949040166699031",
        "humanChannel": {
          "type": "discord",
          "target": "channel:1477949040166699031"
        }
      }
    ]
  }
}
```

## 安装

```bash
cp handler.js ~/.openclaw/hooks/boot-notify/handler.js
cp HOOK.md ~/.openclaw/hooks/boot-notify/HOOK.md
# 创建配置
mkdir -p ~/.openclaw/data
# 编辑 ~/.openclaw/data/notify.json（参考上面的配置）
# 重启 gateway
openclaw gateway restart
```

## 基于

参考 [kleinpanic/oc-boot-notify](https://github.com/kleinpanic/oc-boot-notify)，做了以下适配：
- 用 TODO.md 替代 oc-tasks CLI
- 增加 workspace 路径配置
- 通知消息中文化
- 移除对 oc-tasks 的依赖
