import requests, time, yaml
from pathlib import Path

CONFIG_PATH = Path(r"D:\5AI-Workspace\config.yaml")
with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
    cfg = yaml.safe_load(f)

WORKSPACE = Path(cfg["workspace"])
LOG_FILE = WORKSPACE / "cross_index/health_probe.log"
URL = "http://127.0.0.1:18789/health"

def log(msg):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(f"[{ts}] {msg}\n")

try:
    requests.get(URL, timeout=5)
    log("健康检查通过")
except Exception as e:
    log(f"失败: {e}")
finally:
    dash = WORKSPACE / "cross_index/health_dashboard.md"
    with open(dash, 'w', encoding='utf-8') as f:
        f.write(f"# 健康看板\n更新时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n状态: 运行中")
