---
name: component-library
description: "组件库生成 — 根据设计稿生成 Vue3 组件库（样式+交互+动画），输出可复用组件。"
metadata: {"openclaw":{"emoji":"🧱","requires":{}}}
---

# component-library — 组件库生成

## 触发场景
- 设计稿确认后，需要生成前端组件
- 需要统一的组件风格和规范
- 重构页面时提取公共组件

## 工作流

### 1. 从设计规范提取组件
读取 `DESIGN-SPEC.md`，识别可复用组件：
- 按钮（Button）— 尺寸/颜色/状态
- 卡片（Card）— 布局/阴影/圆角
- 导航（Nav）— 顶栏/底栏/侧栏
- 表单（Form）— 输入框/选择器
- 弹窗（Modal/Dialog）
- 图标（Icon）— Lucide 或自定义 SVG

### 2. 生成组件文件
每个组件一个 `.vue` 文件：

```
src/components/ui/
├── UiButton.vue
├── UiCard.vue
├── UiNav.vue
├── UiModal.vue
└── index.js        ← 统一导出
```

### 3. 组件规范
- **Vue3 Composition API** + `<script setup>`
- **Scoped CSS** — 不污染全局
- **Props** 定义清晰（type + default + validator）
- **Emit** 事件命名统一（kebab-case）
- **Slot** 支持自定义内容
- **动画** 用 Vue `<Transition>` + CSS animation
- **响应式** — 移动优先，用百分比/vw 而非固定 px

### 4. 输出组件文档
```markdown
# UiButton 组件

## Props
| 名称 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| variant | String | 'primary' | primary/secondary/danger |
| size | String | 'md' | sm/md/lg |
| disabled | Boolean | false | 禁用状态 |

## Events
| 事件 | 参数 | 说明 |
|------|------|------|
| click | event | 点击回调 |

## 用法
```vue
<UiButton variant="primary" size="lg" @click="handleClick">
  开始游戏
</UiButton>
```
```

## 注意
- 颜色/字体/间距从设计规范文档读取，不硬编码
- 优先用 Tailwind class，复杂样式用 scoped CSS
- 图标优先用 Lucide Icons（已安装 lucide-vue-next）
- 每个组件必须有 Props 文档
