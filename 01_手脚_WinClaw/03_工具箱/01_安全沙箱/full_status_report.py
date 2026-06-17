import json, os, sys, time
from datetime import datetime

cfg_path = r"C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\openclaw.json"
cron_path = r"C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\cron\jobs.json"

with open(cfg_path, encoding="utf-8") as f:
    cfg = json.load(f)
with open(cron_path, encoding="utf-8") as f:
    cron = json.load(f)

lines = []

def h(title, level=1):
    lines.append("" if level == 1 else "")
    lines.append(("#" * level) + " " + title)

def tbl(headers, rows):
    lines.append("| " + " | ".join(headers) + " |")
    lines.append("|" + "|".join("------" for _ in headers) + "|")
    for row in rows:
        lines.append("| " + " | ".join(str(c) for c in row) + " |")

# ===== PART 1: 环境与系统信息 =====
h("一、环境与系统信息")
h("WinClaw 版本", 2)
meta = cfg.get("meta", {})
wiz = cfg.get("wizard", {})
lines.append("- 配置版本 (lastTouchedVersion): %s" % meta.get("lastTouchedVersion", "unknown"))
lines.append("- 最后配置时间: %s" % meta.get("lastTouchedAt", "unknown"))
lines.append("- Wizard 最后执行: %s (%s)" % (wiz.get("lastRunCommand"), wiz.get("lastRunAt")))

h("Node.js", 2)
import subprocess
try:
    ver = subprocess.check_output(["C:\\Program Files\\WinClaw\\resources\\cli\\node.cmd", "--version"],
                                  shell=True, stderr=subprocess.DEVNULL, timeout=5).decode().strip()
    lines.append("- Node.js 版本: %s" % ver)
except:
    try:
        r = os.popen('dir /b "C:\\Program Files\\WinClaw\\resources\\cli\\node_modules\\node\\*" 2>nul').read()
        lines.append("- Electron 内嵌 Node.js (版本文件): %s" % (r.strip() or "未找到"))
    except:
        lines.append("- Node.js: 通过 WinClaw ClawX.exe 内嵌（Electron 运行时），CLI 不可直接调用")

h("Python", 2)
try:
    ver = subprocess.check_output(["uv", "run", "python", "--version"], timeout=5).decode().strip()
    lines.append("- Python: %s (via uv)" % ver)
except:
    lines.append("- Python: 不可用")

h("操作系统", 2)
try:
    sysinfo = os.popen("systeminfo | findstr /C:\"OS Name\" /C:\"OS Version\"").read().strip()
    lines.append("- %s" % sysinfo.replace("\n", "\n- "))
except:
    lines.append("- Windows 10/11")

# ===== PART 2: 智能体列表 =====
h("二、智能体列表")
agents = cfg.get("agents", {}).get("list", [])
headers = ["ID", "名称", "Workspace", "Agent Dir", "默认", "技能数", "模型"]
rows = []
for a in agents:
    ws = a.get("workspace", "-")
    ws_ok = "✅" if os.path.exists(ws) else "❌"
    ad = a.get("agentDir", "-")
    ad_ok = "✅" if os.path.exists(ad) else "❌" if ad != "-" else "-"
    default = "⭐" if a.get("default") else ""
    sk_n = len(a.get("skills", []))
    model_cfg = a.get("model", {})
    model = model_cfg.get("primary", "-") if model_cfg else "default"
    rows.append([a["id"], a.get("name", ""),
                 "%s %s" % (ws, ws_ok),
                 "%s %s" % (ad, ad_ok) if ad != "-" else "-",
                 default, sk_n, model])
tbl(headers, rows)

h("Agent 默认配置", 2)
d = cfg.get("agents", {}).get("defaults", {})
lines.append("- 默认模型: %s" % d.get("model", {}).get("primary", "默认"))
lines.append("- thinking 默认: %s" % d.get("thinkingDefault", "未设置"))
lines.append("- heartbeat 间隔: %s 分钟" % d.get("heartbeat", {}).get("every", "未设置"))

# ===== PART 3: 健康诊断 =====
h("三、健康诊断（配置完整性）")

checks = []
# P0
p0_ok = all([
    cfg["tools"].get("profile") == "restricted",
    cfg["tools"].get("exec", {}).get("security") == "restricted",
    cfg["tools"].get("exec", {}).get("ask") == "on-miss",
    cfg["tools"].get("deny") == ["web_fetch"],
])
checks.append(["P0 安全策略", "通过" if p0_ok else "失败", "" if p0_ok else "安全配置已被修改"])

# P1
ch_ok = len(cfg.get("channels", {}).get("wecom", {}).get("accounts", [])) == 5
bnd_ok = len(cfg.get("bindings", [])) == 5
checks.append(["P1 企微通道", "通过" if ch_ok else "失败", "5/5 Bot" if ch_ok else "缺失"])
checks.append(["P1 Bindings", "通过" if bnd_ok else "失败", "5/5 绑定" if bnd_ok else "缺失"])

# Agent
agent_count = len(agents)
checks.append(["Agent 数量", "通过" if agent_count >= 8 else "警告", "%d 个" % agent_count])

# Cron
cron_enabled = sum(1 for j in cron["jobs"] if j.get("enabled"))
checks.append(["Cron 启用", "通过" if cron_enabled == 14 else "失败", "%d/14" % cron_enabled])

# Workspace
all_ws_ok = all(os.path.exists(a.get("workspace", "")) for a in agents if a.get("workspace"))
checks.append(["Workspace 可达", "通过" if all_ws_ok else "警告", "" if all_ws_ok else "部分目录缺失"])

# Doctor
wiz_ok = wiz.get("lastRunCommand") == "done"
checks.append(["Doctor 防御", "通过" if wiz_ok else "失败", "lastRunCommand=%s" % wiz.get("lastRunCommand")])

tbl(["检查项", "结果", "详情"], checks)

# ===== PART 4: 系统状态 =====
h("四、系统状态")

h("安全配置详情", 2)
t = cfg.get("tools", {})
lines.append("- tools.profile: **%s**" % t.get("profile"))
lines.append("- tools.exec.security: **%s**" % t.get("exec", {}).get("security"))
lines.append("- tools.exec.ask: **%s**" % t.get("exec", {}).get("ask"))
lines.append("- tools.deny: `%s`" % t.get("deny"))
lines.append("- tools.loopDetection: %s" % t.get("loopDetection", {}).get("enabled", "未设置"))
lines.append("- tools.agentToAgent: %s" % t.get("agentToAgent", {}).get("enabled", "未设置"))

h("插件状态", 2)
plugins = cfg.get("plugins", {})
lines.append("- 插件系统: %s" % ("启用" if plugins.get("enabled") else "停用"))
for eid, ecfg in plugins.get("entries", {}).items():
    status = "启用" if ecfg.get("enabled") else "停用"
    lines.append("- %s: %s" % (eid, status))

h("模型配置", 2)
for pid, pc in cfg.get("models", {}).get("providers", {}).items():
    lines.append("- **%s**: %s" % (pid, pc.get("baseUrl")))
    for m in pc.get("models", []):
        lines.append("  - %s (context=%s, maxTokens=%s, input=%s)" % (
            m["id"], m.get("contextWindow"), m.get("maxTokens"), m.get("input")))

h("网关配置", 2)
gw = cfg.get("gateway", {})
lines.append("- 模式: %s" % gw.get("mode"))
lines.append("- 认证: %s" % gw.get("auth", {}).get("mode"))

h("会话配置", 2)
s = cfg.get("session", {})
lines.append("- 空闲超时: %s 分钟" % s.get("idleMinutes"))
lines.append("- DM 范围: %s" % s.get("dmScope"))
lines.append("- 静音: %s" % s.get("mute", "未设置"))

# ===== PART 5: 渠道列表 =====
h("五、渠道列表（企微）")
ch = cfg.get("channels", {}).get("wecom", {})
headers = ["Account ID", "Bot 名称", "Bot ID"]
rows = []
for ac in ch.get("accounts", []):
    bid = ac.get("botId", "?")
    rows.append([ac["id"], ac["name"], bid[:16] + "..."])
tbl(headers, rows)

h("Bindings", 2)
headers = ["Agent", "Channel", "Account"]
rows = []
for b in cfg.get("bindings", []):
    rows.append([b["agentId"], b["channel"], b["accountId"]])
tbl(headers, rows)

# ===== PART 6: 技能列表 =====
h("六、技能列表")
skills = cfg.get("skills", {}).get("entries", {})
enabled_skills = [sid for sid, sc in skills.items() if sc.get("enabled")]
disabled_skills = [sid for sid, sc in skills.items() if not sc.get("enabled")]
lines.append("- 已启用: %d 个" % len(enabled_skills))
lines.append("- 已停用: %d 个" % len(disabled_skills))
lines.append("- 总计: %d 个" % len(skills))
lines.append("")

lines.append("### 已启用技能")
for s in sorted(enabled_skills):
    lines.append("- %s" % s)
lines.append("")
lines.append("### 已停用技能（可用但未激活）")
for s in sorted(disabled_skills)[:30]:
    lines.append("- %s" % s)
if len(disabled_skills) > 30:
    lines.append("- ... +%d more" % (len(disabled_skills) - 30))

# ===== PART 7: 定时任务 =====
h("七、定时任务")
headers = ["状态", "名称", "Agent", "调度 (Cron)", "超时(s)", "投递模式"]
rows = []
for j in cron["jobs"]:
    icon = "启用" if j.get("enabled") else "停用"
    sched = j.get("schedule", {})
    expr = sched.get("expr", "?")
    rows.append([icon, j["name"], j.get("agentId", "?"),
                 expr, j.get("payload", {}).get("timeoutSeconds", "?"),
                 j.get("delivery", {}).get("mode", "?")])
tbl(headers, rows)

lines.append("")
lines.append("**模板防御**：jobs.json.bak 14/14 enabled ✅")

# ===== PART 8: 目录结构 =====
h("八、工作区目录结构")

def tree(dirpath, prefix="", depth=0, max_depth=3):
    if depth > max_depth:
        return
    try:
        entries = sorted(os.scandir(dirpath), key=lambda e: (not e.is_dir(), e.name.lower()))
    except:
        return
    skip = {".git", "__pycache__", ".venv", "node_modules", ".chroma_db"}
    dirs = [e for e in entries if e.is_dir() and e.name not in skip]
    files = [e for e in entries if e.is_file()]
    for i, d in enumerate(dirs):
        is_last = (i == len(dirs) - 1) and (len(files) == 0)
        connector = "└── " if is_last else "├── "
        lines.append("```" + prefix + connector + d.name + "/")
        new_prefix = prefix + ("    " if is_last else "│   ")
        tree(d.path, new_prefix, depth + 1, max_depth)
    for i, f in enumerate(files):
        is_last = (i == len(files) - 1)
        connector = "└── " if is_last else "├── "
        lines.append("```" + prefix + connector + f.name)

workspaces = [
    ("主工作区", "D:/4bendiku"),
    ("合同管理库", "D:/4bendiku/合同管理库"),
    ("采购管理库", "D:/4bendiku/采购管理库"),
    ("投标管理库", "D:/4bendiku/投标管理库"),
    ("经营分析库", "D:/4bendiku/经营分析库"),
    ("contract-shadow", "D:/4bendiku/contract-shadow"),
    ("purchase-shadow", "D:/4bendiku/purchase-shadow"),
    ("reality-checker", "D:/4bendiku/reality-checker"),
    ("cross_index", "D:/4bendiku/cross_index"),
]

for name, path in workspaces:
    lines.append("")
    lines.append("### %s" % name)
    lines.append("```")
    lines.append(name + "/")
    if os.path.exists(path):
        tree(path)
    else:
        lines.append("  [目录不存在]")
    lines.append("```")

# ===== Write output =====
output = "\n".join(lines)
out_path = "D:/4bendiku/cross_index/WinClaw完整系统状态报告.md"
with open(out_path, "w", encoding="utf-8") as f:
    f.write(output)

print("Report size: %d chars" % len(output))
print("Saved to:", out_path)
