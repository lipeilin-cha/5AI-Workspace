import json, os, re
from datetime import datetime

cfg_path = r"C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\openclaw.json"
cron_path = r"C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\cron\jobs.json"

with open(cfg_path, encoding="utf-8") as f:
    cfg = json.load(f)
with open(cron_path, encoding="utf-8") as f:
    cron = json.load(f)

# Full dump with secret masking
cfg_dump = json.dumps(cfg, indent=2, ensure_ascii=False)
cfg_dump = re.sub(r'"secret": "([A-Za-z0-9_]{4})[A-Za-z0-9_\-]+"', r'"secret": "\1***"', cfg_dump)

cron_dump = json.dumps(cron, indent=2, ensure_ascii=False)

lines = []
lines.append("=" * 60)
lines.append("WinClaw 核心配置全量输出")
lines.append("生成时间: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
lines.append("版本: " + cfg.get("meta", {}).get("lastTouchedVersion", "unknown"))
lines.append("=" * 60)

# Section 1: openclaw.json
lines.append("")
lines.append("# 一、openclaw.json")
lines.append("")
lines.append(cfg_dump)

# Section 2: cron/jobs.json
lines.append("")
lines.append("# 二、cron/jobs.json")
lines.append("")
lines.append(cron_dump)

# Section 3: Summary
lines.append("")
lines.append("# 三、状态合成摘要")
lines.append("")

lines.append("## Agent (8)")
for a in cfg.get("agents", {}).get("list", []):
    ws = a.get("workspace", "")
    ws_short = ws.replace("D:/4bendiku/", "") if ws else ws
    lines.append("- [%s] %s -> %s" % (a["id"], a["name"], ws_short))

lines.append("")
lines.append("## 安全策略")
t = cfg.get("tools", {})
lines.append("- profile: %s" % t.get("profile"))
lines.append("- exec.security: %s" % t.get("exec", {}).get("security"))
lines.append("- exec.ask: %s" % t.get("exec", {}).get("ask"))
lines.append("- deny: %s" % t.get("deny"))

lines.append("")
lines.append("## 企微通道")
for ac in cfg.get("channels", {}).get("wecom", {}).get("accounts", []):
    bid = ac.get("botId", "?")
    lines.append("- [%s] %s | botId: %s..." % (ac["id"], ac["name"], bid[:12]))

lines.append("")
lines.append("## 模型")
for pid, pc in cfg.get("models", {}).get("providers", {}).items():
    for m in pc.get("models", []):
        lines.append("- %s / %s (ctx=%s, max=%s)" % (pid, m["id"],
            m.get("contextWindow"), m.get("maxTokens")))

lines.append("")
lines.append("## Cron (14 jobs)")
for j in cron["jobs"]:
    icon = "+" if j.get("enabled") else "-"
    expr = j.get("schedule", {}).get("expr", "?")
    to = j.get("payload", {}).get("timeoutSeconds", "?")
    lines.append("-[%s] %s | %s | timeout=%ss" % (icon, j["name"], expr, to))

lines.append("")
lines.append("## Doctor 防御")
w = cfg.get("wizard", {})
lines.append("- lastRunCommand: %s" % w.get("lastRunCommand"))
lines.append("- lastRunVersion: %s" % w.get("lastRunVersion"))
meta = cfg.get("meta", {})
lines.append("- p0_optimized: %s" % meta.get("p0_optimized"))
lines.append("- p1_optimized: %s" % meta.get("p1_optimized"))
lines.append("- p2_optimized: %s" % meta.get("p2_optimized"))
lines.append("- p3_optimized: %s" % meta.get("p3_optimized"))

lines.append("")
lines.append("## D盘工作区文件量")
for name, path in [
    ("主工作区", "D:/4bendiku"),
    ("合同管理库", "D:/4bendiku/合同管理库"),
    ("采购管理库", "D:/4bendiku/采购管理库"),
    ("投标管理库", "D:/4bendiku/投标管理库"),
    ("经营分析库", "D:/4bendiku/经营分析库"),
    ("cross_index", "D:/4bendiku/cross_index"),
]:
    if os.path.exists(path):
        count = sum(1 for _ in os.scandir(path))
        lines.append("- %s: ~%d files/dirs" % (name, count))

lines.append("")
lines.append("## Cron 模板")
bak_path = cron_path + ".bak"
if os.path.exists(bak_path):
    with open(bak_path, encoding="utf-8") as f:
        bak = json.load(f)
    bak_on = sum(1 for j in bak["jobs"] if j.get("enabled"))
    lines.append("- jobs.json.bak: %d/14 enabled" % bak_on)
lines.append("- Live-Bak 一致: YES" if bak_on == 14 else "- Live-Bak 一致: NO")

output = "\n".join(lines)

# Save
out_path = "D:/4bendiku/cross_index/WinClaw核心配置全量.md"
with open(out_path, "w", encoding="utf-8") as f:
    f.write(output)

print("Saved:", out_path)
print("Length:", len(output), "chars")
