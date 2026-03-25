---
name: image-slicer
description: "切图工具 — 从设计稿/参考图中切出 UI 素材（图标/背景/精灵图），输出优化后的 PNG/SVG。"
metadata: {"openclaw":{"emoji":"✂️","requires":{"bins":["python3"]}}}
---

# image-slicer — 切图

## 触发场景
- 用户发了设计稿需要切素材
- 需要从大图中提取图标、背景、按钮等元素
- 需要生成不同尺寸的适配图

## 工具

使用 Python Pillow 库（已安装）进行切图：

```python
from PIL import Image

img = Image.open("设计稿.png")
# 裁切指定区域
element = img.crop((left, top, right, bottom))
element.save("output.png")
```

## 工作流

### 1. 分析设计稿
- 用 image 工具分析图片，识别各个 UI 元素位置
- 列出需要切出的素材清单

### 2. 切图
- 按坐标裁切每个元素
- 透明背景处理（如需要）
- 输出到 `public/images/` 或 `assets/` 目录

### 3. 优化
- 压缩 PNG（去掉无用 metadata）
- 生成 @1x/@2x/@3x 多倍图（如需要）
- SVG 矢量化（简单图形用代码生成）

### 4. 输出素材清单
```markdown
# 素材清单

| 文件名 | 尺寸 | 用途 | 格式 |
|--------|------|------|------|
| icon-home.png | 24×24 | 首页图标 | PNG |
| bg-hero.png | 428×300 | 首页背景 | PNG |
| btn-start.svg | 200×48 | 开始按钮 | SVG |
```

## 注意
- 切图前先跟用户确认素材清单
- 背景图用 object-fit 而非固定裁切
- 优先用 SVG/CSS 而非位图（减少体积）
- 用户提供的参考图做全屏背景时，用 image 工具定位元素坐标
