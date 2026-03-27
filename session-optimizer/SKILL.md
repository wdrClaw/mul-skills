# session-optimizer — Session & Token 优化技能

## 触发条件
- 心跳时自动运行监控
- 用户说"token报告"、"session优化"、"消耗分析"
- Context > 70% 时自动触发

## 功能

### 1. Context 监控（每次心跳）
运行 `session_status` 检查 Context 百分比：
- **> 70%**: 执行 `/compact`，日志记录
- **> 85%**: 提醒老板建议 `/reset`，先保存上下文到 memory
- **> 95%**: 自动保存上下文后强制建议 reset

### 2. Token 消耗报告
运行 `scripts/usage-report.py` 分析 session jsonl 文件：
```bash
python3 <skill-dir>/scripts/usage-report.py
```
输出：每日 token 消耗、费用、API 调用次数、趋势

### 3. 记忆瘦身
运行 `scripts/memory-slim.py` 检查 MEMORY.md 大小：
```bash
python3 <skill-dir>/scripts/memory-slim.py
```
- MEMORY.md > 1KB: 警告，建议精简
- 检查 vault/ 目录是否有对应详细文件
- 检查 qmd 索引是否需要更新

### 4. 模型路由建议
- 默认: Sonnet（日常+代码）
- 检测到关键词（架构/决策/审核/安全审计）: 建议切 Opus
- reset 后提醒恢复到 Sonnet

### 5. Session 清洁规则
- 不同任务切换: 建议 reset
- 对话超 20 轮: 建议 compact 或 reset
- reset 前: 自动检查 TODO.md 和 memory 是否已更新

## 安全
- 纯本地运行，不发送任何数据到外部
- 不自动修改 openclaw.json
- 不自动 reset（只建议，除非 > 95%）
- 所有操作写日志到 memory/

## 配置
见 `config.json`
