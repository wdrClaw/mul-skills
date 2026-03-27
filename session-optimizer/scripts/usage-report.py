#!/usr/bin/env python3
"""Token 消耗报告 — 分析 OpenClaw session 文件"""

import json
import os
import sys
from pathlib import Path
from datetime import datetime

def analyze_session(session_file):
    """分析单个 session 文件的 token 消耗"""
    daily = {}
    total = {'input': 0, 'output': 0, 'cache_read': 0, 'cache_write': 0, 'cost': 0, 'calls': 0}
    
    with open(session_file, 'r') as f:
        for line in f:
            try:
                d = json.loads(line.strip())
                if d.get('type') != 'message':
                    continue
                msg = d.get('message', {})
                usage = msg.get('usage', {})
                if not usage:
                    continue
                
                inp = usage.get('input', 0)
                out = usage.get('output', 0)
                cr = usage.get('cacheRead', 0)
                cw = usage.get('cacheWrite', 0)
                cost_info = usage.get('cost', {})
                cost = cost_info.get('total', 0) if isinstance(cost_info, dict) else 0
                
                if inp or out or cr or cw:
                    total['input'] += inp
                    total['output'] += out
                    total['cache_read'] += cr
                    total['cache_write'] += cw
                    total['cost'] += cost
                    total['calls'] += 1
                    
                    ts = d.get('timestamp', '')[:10]
                    if ts:
                        if ts not in daily:
                            daily[ts] = {'input': 0, 'output': 0, 'cache_read': 0, 'cost': 0, 'calls': 0}
                        daily[ts]['input'] += inp
                        daily[ts]['output'] += out
                        daily[ts]['cache_read'] += cr
                        daily[ts]['cost'] += cost
                        daily[ts]['calls'] += 1
            except:
                pass
    
    return total, daily

def format_report(total, daily):
    """格式化报告"""
    lines = []
    lines.append("=" * 50)
    lines.append("📊 Token 消耗报告")
    lines.append("=" * 50)
    lines.append(f"API 调用次数: {total['calls']:,}")
    lines.append(f"输入 tokens:  {total['input']:,}")
    lines.append(f"输出 tokens:  {total['output']:,}")
    lines.append(f"缓存读取:    {total['cache_read']:,}")
    lines.append(f"缓存写入:    {total['cache_write']:,}")
    lines.append(f"预估总费用:  ${total['cost']:.2f}")
    lines.append("")
    lines.append("📅 每日明细:")
    
    for day in sorted(daily.keys()):
        d = daily[day]
        lines.append(f"  {day}: {d['calls']}次 | out:{d['output']:,} | cache:{d['cache_read']:,} | ${d['cost']:.2f}")
    
    # 最近7天平均
    recent_days = sorted(daily.keys())[-7:]
    if recent_days:
        recent_cost = sum(daily[d]['cost'] for d in recent_days)
        avg = recent_cost / len(recent_days)
        lines.append(f"\n📈 最近{len(recent_days)}天平均: ${avg:.2f}/天")
        lines.append(f"📈 预估月费: ${avg * 30:.2f}/月")
    
    return "\n".join(lines)

def find_latest_session():
    """找到最新的 main agent session 文件"""
    session_dir = Path.home() / '.openclaw' / 'agents' / 'main' / 'sessions'
    if not session_dir.exists():
        return None
    
    sessions = list(session_dir.glob('*.jsonl'))
    if not sessions:
        return None
    
    # 按修改时间排序，取最新
    return max(sessions, key=lambda p: p.stat().st_mtime)

if __name__ == '__main__':
    session_file = sys.argv[1] if len(sys.argv) > 1 else None
    
    if not session_file:
        session_file = find_latest_session()
        if not session_file:
            print("❌ 未找到 session 文件")
            sys.exit(1)
    
    print(f"分析文件: {session_file}")
    print(f"文件大小: {os.path.getsize(session_file) / 1024 / 1024:.1f} MB")
    print()
    
    total, daily = analyze_session(str(session_file))
    print(format_report(total, daily))
