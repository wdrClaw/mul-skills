---
name: ui-mockup
description: "UI 设计出图 — 用 Google Stitch 或 AI 生成高保真界面设计稿，输出截图+设计规范文档。"
metadata: {"openclaw":{"emoji":"🎨","requires":{}}}
---

# ui-mockup — UI 设计出图

## 触发场景
- 用户说"设计一个XX页面"、"出个设计稿"、"画个界面"
- 新功能开发前的 UI 设计阶段
- 需要生成高保真 mockup

## 工作流

### 1. 需求确认
- 确认页面类型（移动端/PC/平板）
- 确认设计风格（参考 App/网站）
- 确认核心功能和交互

### 2. 使用 Google Stitch 生成设计
打开浏览器访问 https://stitch.withgoogle.com/

**Prompt 模板：**
```
Design a [页面类型] for [产品名].
Style: [风格描述，如 modern, minimal, gamified, Duolingo-like]
Device: [iPhone 13 Pro Max / iPad / Desktop]
Include: [功能列表]
Color scheme: [配色]
Language: Chinese
```

### 3. 导出设计稿
- 在 Stitch 中导出 HTML/CSS
- 截图保存为 PNG（用 browser screenshot）
- 保存到项目 `shared/designs/` 目录

### 4. 输出设计规范文档
为每个页面输出 `DESIGN-SPEC.md`：
```markdown
# 页面名称 — 设计规范

## 布局
- 设备: iPhone 13 Pro Max (428×926)
- 安全区: top 47px, bottom 34px

## 配色
- 主色: #XXX
- 辅色: #XXX
- 背景: #XXX

## 字体
- 标题: 18px/700
- 正文: 14px/400
- 字体栈: -apple-system, PingFang SC, ...

## 组件列表
- [ ] Header
- [ ] Card
- [ ] Button
- [ ] ...

## 交互说明
- 点击XX → 跳转到YY
- 滑动XX → 触发ZZ

## 设计稿
![mockup](./designs/页面名.png)
```

## 注意
- 设计稿必须经用户确认后才能进入编码阶段
- 用户发参考图 = 最终规格，不自由发挥
- 移动端优先，考虑触控操作
