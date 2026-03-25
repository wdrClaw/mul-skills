---
name: ui-design-flow
description: "UI 设计工作流总控 — 串联设计出图→切图→组件库→动画→代码的完整流程，确保先设计后编码。"
metadata: {"openclaw":{"emoji":"🎯","requires":{}}}
---

# ui-design-flow — UI 设计工作流

## ⚠️ 核心原则
**先设计，后编码。绝对不能跳过设计直接写代码。**

## 完整流程

```
需求确认 → 设计出图 → 用户确认 → 切图 → 组件库 → 动画 → 编码 → 用户验收
   ↑                      ↓ 不通过
   └──────────────────────┘
```

### Phase 1: 需求（10分钟）
- 确认页面功能和交互
- 确认目标设备和尺寸
- 收集参考图/竞品截图
- 输出：需求文档

### Phase 2: 设计出图（ui-mockup skill）
- 用 Google Stitch 生成设计稿
- 或根据用户参考图还原
- 输出：设计稿 PNG + DESIGN-SPEC.md
- **🔴 必须等用户确认才能继续**

### Phase 3: 切图（image-slicer skill）
- 从确认的设计稿中切出素材
- 图标/背景/精灵图/装饰元素
- 输出：素材文件 + 素材清单

### Phase 4: 组件库（component-library skill）
- 根据设计规范生成 Vue3 组件
- 定义 Props/Events/Slots
- 输出：组件文件 + 组件文档

### Phase 5: 动画（animation-gen skill）
- 定义页面过渡和交互动效
- CSS/SVG/Canvas 动画实现
- 输出：动画代码 + 动画规范

### Phase 6: 页面编码
- 用组件库 + 素材 + 动画组装页面
- 对接后端 API
- 输出：完整页面代码

### Phase 7: 用户验收
- 截图/录屏展示效果
- 用户确认或提修改意见
- 不通过 → 回到对应阶段修改

## 目录结构
```
project/
├── shared/
│   ├── designs/           ← 设计稿
│   │   ├── home.png
│   │   └── game-play.png
│   ├── DESIGN-SPEC.md     ← 设计规范
│   └── ASSET-LIST.md      ← 素材清单
├── frontend/
│   ├── public/images/     ← 切图素材
│   ├── src/components/ui/ ← 组件库
│   └── src/views/         ← 页面代码
```

## 关键检查点
- [ ] 设计稿已确认？→ 才能切图
- [ ] 素材已切好？→ 才能建组件
- [ ] 组件库已建？→ 才能写页面
- [ ] 用户参考图？→ 严格照图还原，不自由发挥
