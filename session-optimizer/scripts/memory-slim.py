#!/usr/bin/env python3
"""记忆瘦身检查 — 确保 MEMORY.md 保持精简索引式"""

import os
import sys
import subprocess
from pathlib import Path

WORKSPACE = Path(os.environ.get('WORKSPACE', Path.home() / 'ai-factory' / 'workspace'))
MEMORY_MD = WORKSPACE / 'MEMORY.md'
VAULT_DIR = WORKSPACE / 'vault'
QMD_CMD = '/Users/miniwdr/.bun/bin/qmd'
MAX_MEMORY_BYTES = 1024  # 1KB 上限

def check_memory_size():
    """检查 MEMORY.md 大小"""
    if not MEMORY_MD.exists():
        return 0, "⚠️ MEMORY.md 不存在"
    
    size = MEMORY_MD.stat().st_size
    if size > MAX_MEMORY_BYTES:
        return size, f"❌ MEMORY.md 过大: {size} bytes (上限 {MAX_MEMORY_BYTES})"
    return size, f"✅ MEMORY.md 精简: {size} bytes"

def check_vault():
    """检查 vault 目录状态"""
    if not VAULT_DIR.exists():
        return "⚠️ vault/ 目录不存在，建议创建"
    
    md_files = list(VAULT_DIR.rglob('*.md'))
    return f"✅ vault/ 有 {len(md_files)} 个详细文件"

def check_qmd():
    """检查 qmd 索引状态"""
    try:
        result = subprocess.run(
            [QMD_CMD, 'status'],
            capture_output=True, text=True, timeout=10
        )
        output = result.stdout
        
        # 检查是否有待 embedding 的文件
        for line in output.split('\n'):
            if 'Pending' in line and 'need embedding' in line:
                return f"⚠️ {line.strip()} — 运行 `qmd embed`"
        
        return "✅ qmd 索引已更新"
    except Exception as e:
        return f"❌ qmd 检查失败: {e}"

def check_daily_logs():
    """检查最近的 memory 日志"""
    memory_dir = WORKSPACE / 'memory'
    if not memory_dir.exists():
        return "⚠️ memory/ 目录不存在"
    
    logs = sorted(memory_dir.glob('202*.md'), reverse=True)
    if not logs:
        return "⚠️ 没有每日日志"
    
    latest = logs[0].name
    count = len(logs)
    
    # 检查超过30天的日志
    old_logs = [f for f in logs if f.name < '2026-02-25.md']  # 粗略判断
    
    msg = f"✅ {count} 个日志, 最新: {latest}"
    if old_logs:
        msg += f"\n  ℹ️ {len(old_logs)} 个超过30天，可考虑归档"
    
    return msg

if __name__ == '__main__':
    print("=" * 50)
    print("🧠 记忆系统健康检查")
    print("=" * 50)
    
    size, msg = check_memory_size()
    print(f"\n📄 MEMORY.md: {msg}")
    
    print(f"\n📁 Vault: {check_vault()}")
    print(f"\n🔍 QMD: {check_qmd()}")
    print(f"\n📝 日志: {check_daily_logs()}")
    
    # 总结建议
    print("\n" + "=" * 50)
    if size > MAX_MEMORY_BYTES:
        print("⚡ 建议: MEMORY.md 过大，需要精简到索引式")
        print("   把详细内容移到 vault/ 目录")
    else:
        print("✅ 记忆系统状态良好")
