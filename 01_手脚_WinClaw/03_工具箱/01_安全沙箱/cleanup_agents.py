import json
cfg_path = r"C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\openclaw.json"
with open(cfg_path, encoding="utf-8") as f:
    cfg = json.load(f)

# Remove stale agents (both original and Doctor-resurrected)
cfg["agents"]["list"] = [a for a in cfg["agents"]["list"] if a["id"] not in ("agent-3", "agent-4", "agent-19", "agent-20")]

with open(cfg_path, "w", encoding="utf-8") as f:
    json.dump(cfg, f, indent=2, ensure_ascii=False)

print("Remaining agents:", len(cfg["agents"]["list"]))
for a in cfg["agents"]["list"]:
    print("  [%s] %s" % (a["id"], a["name"]))
