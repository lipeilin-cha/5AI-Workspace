import yaml
import os
from pathlib import Path

CONFIG_PATH = Path(r"D:\5AI-Workspace\config.yaml")
if CONFIG_PATH.exists():
    with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
        cfg = yaml.safe_load(f)
    WORKSPACE = Path(cfg["workspace"]).resolve()
else:
    WORKSPACE = Path(r"D:\5AI-Workspace").resolve()

PROTECTED_FILES = [
    WORKSPACE / "config.yaml",
    WORKSPACE / "SOUL.md",
    WORKSPACE / "AGENTS.md",
    WORKSPACE / "HEARTBEAT.md"
]

def is_operation_safe(path: str) -> bool:
    p = Path(path).resolve()
    return p not in PROTECTED_FILES

if __name__ == "__main__":
    print("安全沙箱已加载")
