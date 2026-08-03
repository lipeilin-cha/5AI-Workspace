# -*- coding: utf-8 -*-
"""
fix_tasks_xml2.py — 通过 cmd 重定向导出 XML → 替换 Command → 重注册
修复 0x80070002 根因：<Command>python</Command>（裸命令）→ 绝对路径
"""
import re
import subprocess
import sys
from pathlib import Path

PY_ABS = r"C:\Users\lipeilin\AppData\Local\Programs\Python\Python312\python.exe"
TASKS = [
    "WinClaw-AutoFixP0", "WinClaw-Canary", "WinClaw-ConsistencyCheck",
    "WinClaw-DailyHealth", "WinClaw-Dream", "WinClaw-EmergencyKill",
    "WinClaw-FAQ", "WinClaw-FinopsReport", "WinClaw-GitBackup",
    "WinClaw-Harvest", "WinClaw-Heartbeat", "WinClaw-HumanCommitRatio",
    "WinClaw-HybridSearch", "WinClaw-IsolationCheck", "WinClaw-KnowledgeHealth",
    "WinClaw-LogCleaner", "WinClaw-MemoryCompress", "WinClaw-OrphanTracker",
    "WinClaw-RebuildIndex", "WinClaw-SafetyCheck", "WinClaw-WatchConfig",
    "WinClaw-Watchdog",
]

WORK = Path(r"C:\Users\lipeilin\AppData\Roaming\winclaw\.openclaw\workspace\task_xmls")
WORK.mkdir(exist_ok=True)

dry_run = "--dry-run" in sys.argv
ok, fail, skipped = 0, 0, 0
for name in TASKS:
    xml_file = WORK / f"{name}.xml"
    # 1. cmd 重定向导出（避免管道编码转换）
    r = subprocess.run(
        ["cmd", "/c", f"schtasks /query /tn {name} /xml > {xml_file}"],
        capture_output=True, timeout=60,
    )
    if not xml_file.exists() or xml_file.stat().st_size == 0:
        print(f"  ❌ {name}: 导出失败")
        fail += 1
        continue

    # 2. 解码（GBK 或 UTF-16）
    xml_bytes = xml_file.read_bytes()
    xml = None
    for enc in ("gbk", "utf-16"):
        try:
            xml = xml_bytes.decode(enc)
            break
        except Exception:
            continue
    if xml is None:
        print(f"  ❌ {name}: 无法解码 XML")
        fail += 1
        continue

    # 3. 替换 Command
    patterns = [
        ("<Command>python</Command>", f"<Command>{PY_ABS}</Command>"),
        ('<Command>"python"</Command>', f'<Command>"{PY_ABS}"</Command>'),
        ("<Command>python.exe</Command>", f"<Command>{PY_ABS}</Command>"),
    ]
    replaced = False
    new_xml = xml
    for pat, rep in patterns:
        if pat in new_xml:
            new_xml = new_xml.replace(pat, rep)
            replaced = True
    if not replaced:
        print(f"  ⏭ {name}: Command 非裸 python，跳过")
        skipped += 1
        continue

    if dry_run:
        print(f"  [预览] {name}: Command → {PY_ABS}")
        continue

    # 4. 写回 UTF-16 并重注册（直接调用 schtasks，避免 cmd 嵌套引号）
    new_file = WORK / f"{name}_fixed.xml"
    new_file.write_bytes(new_xml.encode("utf-16"))
    r2 = subprocess.run(
        ["schtasks", "/create", "/f", "/tn", name, "/xml", str(new_file)],
        capture_output=True, timeout=60,
    )
    out = (r2.stdout + r2.stderr).decode("gbk", errors="ignore")
    if r2.returncode == 0 and "成功" in out:
        ok += 1
        print(f"  ✅ {name}: 已重注册")
    else:
        fail += 1
        print(f"  ❌ {name}: 重注册失败 rc={r2.returncode} {out.strip()[:150]}")

if not dry_run:
    print(f"\n完成: 成功 {ok} / 失败 {fail} / 跳过 {skipped}")
    sys.exit(1 if fail else 0)
