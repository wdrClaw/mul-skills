---
name: animation-gen
description: "动画/动效生成 — CSS动画、Lottie、SVG动画、游戏精灵动画，输出可用的动画代码和资源。"
metadata: {"openclaw":{"emoji":"✨","requires":{"bins":["python3","ffmpeg"]}}}
---

# animation-gen — 动画生成

## 触发场景
- 需要页面过渡动画
- 需要按钮/卡片/元素交互动效
- 需要游戏角色精灵动画
- 需要 loading/进度条动画
- 需要生成短视频/GIF 预览

## 动画类型

### 1. CSS Animation（推荐，零依赖）
适用：过渡、悬浮、出场入场、脉冲、摇晃

```css
@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}
```

**Vue 配合：**
```vue
<Transition name="fade-up">
  <div v-if="show">内容</div>
</Transition>
```

### 2. SVG Animation（矢量动画）
适用：图标动画、路径描绘、形变

```html
<svg>
  <circle r="10">
    <animate attributeName="r" values="10;20;10" dur="1s" repeatCount="indefinite"/>
  </circle>
</svg>
```

### 3. Canvas/精灵图动画（游戏用）
适用：角色动作、粒子特效、打击效果

```javascript
// 精灵图帧动画
const frames = [frame1, frame2, frame3, ...];
let currentFrame = 0;
setInterval(() => {
  ctx.drawImage(spriteSheet, frames[currentFrame].x, frames[currentFrame].y, w, h, dx, dy, dw, dh);
  currentFrame = (currentFrame + 1) % frames.length;
}, 1000 / fps);
```

### 4. GIF/视频预览（展示用）
使用 ffmpeg + Python 生成：

```python
# 截取多帧 → 合成 GIF
import subprocess
subprocess.run(["ffmpeg", "-framerate", "10", "-i", "frame_%03d.png", "-vf", "scale=320:-1", "preview.gif"])
```

## 工作流

### 1. 确认动画需求
- 什么元素需要动画？
- 触发条件？（进入视口/点击/hover/定时）
- 持续时间和缓动函数？
- 参考动画（Dribbble/其他App）？

### 2. 生成动画代码
- 优先 CSS animation（性能最好）
- 复杂路径用 SVG animate
- 游戏动效用 Canvas + requestAnimationFrame
- 输出到对应的 `.vue` 组件

### 3. 预览
- 用浏览器截图/录屏展示效果
- 如需要生成 GIF 预览用 ffmpeg

### 4. 输出动画规范
```markdown
# 动画规范

## 全局
- 默认缓动: cubic-bezier(0.34, 1.56, 0.64, 1)
- 默认时长: 300ms
- 减少动画: prefers-reduced-motion 支持

## 动画列表
| 名称 | 类型 | 时长 | 触发 | 用于 |
|------|------|------|------|------|
| fadeInUp | CSS | 300ms | 进入 | 卡片 |
| popIn | CSS | 250ms | 出现 | 弹窗 |
| shake | CSS | 250ms | 错误 | 输入框 |
```

## 注意
- 移动端动画要考虑性能（避免 layout thrashing）
- 用 transform/opacity 而非 top/left/width（GPU 加速）
- 游戏动画用 requestAnimationFrame 而非 setInterval
- prefers-reduced-motion 媒体查询支持无障碍
