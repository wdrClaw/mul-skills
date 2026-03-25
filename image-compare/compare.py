#!/usr/bin/env python3
"""
图片对比工具 — 像素级对比设计稿和UI截图的还原度
用法: python3 compare.py <设计稿> <截图> [输出目录]
"""
import sys
import os
from PIL import Image, ImageDraw
import math

def compare_images(design_path, screenshot_path, output_dir=None):
    """对比两张图片，输出还原度和差异热力图"""
    
    # 加载图片
    design = Image.open(design_path).convert("RGB")
    screenshot = Image.open(screenshot_path).convert("RGB")
    
    print(f"设计稿: {design.size}")
    print(f"截图:   {screenshot.size}")
    
    # 统一尺寸（以截图为基准缩放设计稿）
    if design.size != screenshot.size:
        print(f"尺寸不同，缩放设计稿 {design.size} → {screenshot.size}")
        design = design.resize(screenshot.size, Image.LANCZOS)
    
    w, h = design.size
    total_pixels = w * h
    
    # 像素级对比
    design_px = design.load()
    screenshot_px = screenshot.load()
    
    match_count = 0
    close_count = 0  # 接近匹配（容差内）
    diff_map = Image.new("RGB", (w, h), (0, 0, 0))
    diff_px = diff_map.load()
    
    tolerance = 30  # RGB 每通道容差
    
    total_diff = 0
    
    for y in range(h):
        for x in range(w):
            r1, g1, b1 = design_px[x, y]
            r2, g2, b2 = screenshot_px[x, y]
            
            dr = abs(r1 - r2)
            dg = abs(g1 - g2)
            db = abs(b1 - b2)
            
            pixel_diff = (dr + dg + db) / 3.0  # 平均差异 0-255
            total_diff += pixel_diff
            
            if dr <= tolerance and dg <= tolerance and db <= tolerance:
                if dr <= 10 and dg <= 10 and db <= 10:
                    match_count += 1
                    diff_px[x, y] = (0, 200, 0)  # 绿色 = 完美匹配
                else:
                    close_count += 1
                    diff_px[x, y] = (200, 200, 0)  # 黄色 = 接近
            else:
                # 红色强度表示差异大小
                intensity = min(255, int(pixel_diff * 3))
                diff_px[x, y] = (intensity, 0, 0)  # 红色 = 差异
    
    # 计算还原度
    exact_match_pct = (match_count / total_pixels) * 100
    close_match_pct = ((match_count + close_count) / total_pixels) * 100
    avg_diff = total_diff / total_pixels  # 平均像素差异 0-255
    similarity_pct = max(0, (1 - avg_diff / 128) * 100)  # 归一化到百分比
    
    # SSIM 简化版（基于亮度对比）
    ssim = calculate_ssim(design, screenshot)
    
    # 输出结果
    print(f"\n{'='*40}")
    print(f"📊 对比结果")
    print(f"{'='*40}")
    print(f"精确匹配像素: {match_count:,} / {total_pixels:,} ({exact_match_pct:.1f}%)")
    print(f"容差内匹配:   {match_count + close_count:,} / {total_pixels:,} ({close_match_pct:.1f}%)")
    print(f"平均像素差异: {avg_diff:.1f} / 255")
    print(f"像素相似度:   {similarity_pct:.1f}%")
    print(f"结构相似度(SSIM): {ssim:.3f} ({ssim*100:.1f}%)")
    print(f"{'='*40}")
    
    # 综合评分
    score = (close_match_pct * 0.3 + similarity_pct * 0.3 + ssim * 100 * 0.4)
    print(f"🎯 综合还原度: {score:.1f}%")
    
    if score >= 95:
        print("✅ 完美还原")
    elif score >= 85:
        print("👍 优秀（细节微调）")
    elif score >= 70:
        print("⚠️ 合格（需要修改）")
    else:
        print("❌ 不合格（重做）")
    
    # 保存差异热力图
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        diff_path = os.path.join(output_dir, "diff-heatmap.png")
        diff_map.save(diff_path)
        print(f"\n差异热力图: {diff_path}")
        
        # 并排对比图
        side_by_side = Image.new("RGB", (w * 3, h))
        side_by_side.paste(design, (0, 0))
        side_by_side.paste(screenshot, (w, 0))
        side_by_side.paste(diff_map, (w * 2, 0))
        
        # 加标签
        draw = ImageDraw.Draw(side_by_side)
        draw.rectangle([(0, 0), (w, 30)], fill=(0, 0, 0, 180))
        draw.rectangle([(w, 0), (w*2, 30)], fill=(0, 0, 0, 180))
        draw.rectangle([(w*2, 0), (w*3, 30)], fill=(0, 0, 0, 180))
        draw.text((10, 5), "Design", fill=(255, 255, 255))
        draw.text((w + 10, 5), "Screenshot", fill=(255, 255, 255))
        draw.text((w*2 + 10, 5), f"Diff ({score:.0f}%)", fill=(255, 255, 255))
        
        compare_path = os.path.join(output_dir, "compare-side-by-side.png")
        side_by_side.save(compare_path)
        print(f"并排对比:   {compare_path}")
    
    return {
        "exact_match": exact_match_pct,
        "close_match": close_match_pct,
        "similarity": similarity_pct,
        "ssim": ssim,
        "score": score,
    }

def calculate_ssim(img1, img2, window_size=8):
    """简化版 SSIM（结构相似度）"""
    w, h = img1.size
    
    # 转灰度
    g1 = img1.convert("L")
    g2 = img2.convert("L")
    p1 = g1.load()
    p2 = g2.load()
    
    c1 = 6.5025  # (0.01 * 255)^2
    c2 = 58.5225  # (0.03 * 255)^2
    
    ssim_sum = 0
    count = 0
    
    for y in range(0, h - window_size, window_size):
        for x in range(0, w - window_size, window_size):
            # 窗口内的像素
            vals1 = []
            vals2 = []
            for dy in range(window_size):
                for dx in range(window_size):
                    vals1.append(p1[x + dx, y + dy])
                    vals2.append(p2[x + dx, y + dy])
            
            n = len(vals1)
            mu1 = sum(vals1) / n
            mu2 = sum(vals2) / n
            
            sigma1_sq = sum((v - mu1) ** 2 for v in vals1) / n
            sigma2_sq = sum((v - mu2) ** 2 for v in vals2) / n
            sigma12 = sum((v1 - mu1) * (v2 - mu2) for v1, v2 in zip(vals1, vals2)) / n
            
            numerator = (2 * mu1 * mu2 + c1) * (2 * sigma12 + c2)
            denominator = (mu1 ** 2 + mu2 ** 2 + c1) * (sigma1_sq + sigma2_sq + c2)
            
            ssim_sum += numerator / denominator if denominator > 0 else 0
            count += 1
    
    return ssim_sum / count if count > 0 else 0

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("用法: python3 compare.py <设计稿> <截图> [输出目录]")
        print("示例: python3 compare.py design.png screenshot.png ./diff-output")
        sys.exit(1)
    
    design = sys.argv[1]
    screenshot = sys.argv[2]
    output = sys.argv[3] if len(sys.argv) > 3 else None
    
    compare_images(design, screenshot, output)
