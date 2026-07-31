#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WinClaw v1.5 - Config Self-Heal (fix_correct.py)
功能：配置自愈引擎 —— 防 Doctor 清洗 + 黄金基线一致性守护
触发：ConfigHealthCheck cron（每5分钟）/ Watchdog / 手动

检查项：
1. openclaw.json 安全字段完整性（allowedPaths/deniedPaths/sandbox.mode）
2. 配置与黄金基线 SHA256 一致性
3. 安全字段缺失时从 golden 基线恢复补写

注意：allowedPaths/deniedPaths/sandbox 为白皮书 v1.5 扩展字段（非官方 schema），
Doctor 重启可能清洗；本脚本在检测到缺失时重新补写，阻止漂移。
"""

import os, sys, json, hashlib, shutil, argparse
from datetime import datetime

WINCLAW_HOME = os.environ.get("WINCLAW_HOME", "C:\\WinClaw_Vault")
GOLDEN_FILE = os.path.join(WINCLAW_HOME, "_备份恢复", "openclaw.golden.json")
LOG_FILE = os.path.join(WINCLAW_HOME, "logs", "fix_correct.log")

# 安全字段定义（白皮书 v1.5 §2.x 扩展）
SEC_FIELDS = {
    "allowedPaths": ["C:\\WinClaw_Vault", "%APPDATA%\\winclaw", "%LOCALAPPDATA%\\Programs\\WinClaw"],
    "deniedPaths": ["C:\\Windows", "C:\\Program Files", "C:\\Program Files (x86)",
                    "%USERPROFILE%\\Documents", "%USERPROFILE%\\Desktop", "%USERPROFILE%\\Downloads"],
    "sandbox": {"mode": "all"},
}

def resolve_config_path():
    """多候选路径：cron/隔离上下文 APPDATA 可能为空"""
    candidates = [
        os.path.join(os.environ.get("APPDATA", ""), "winclaw", ".openclaw", "openclaw.json"),
        os.path.join(WINCLAW_HOME, "openclaw.json"),
        r"C:\Users\lipeilin\AppData\Roaming\winclaw\.openclaw\openclaw.json",
    ]
    for c in candidates:
        if c and os.path.exists(c):
            return c
    return candidates[0]

CONFIG_PATH = resolve_config_path()

def log(msg):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().isoformat()}] {msg}\n")

def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def check_security_fields(cfg):
    """返回缺失字段列表"""
    missing = []
    for key in SEC_FIELDS:
        if key == "sandbox":
            if not isinstance(cfg.get("sandbox"), dict) or cfg.get("sandbox", {}).get("mode") is None:
                missing.append(key)
        elif cfg.get(key) is None:
            missing.append(key)
    return missing

def patch_security_fields(cfg):
    """补写安全字段（仅补缺失项，不覆盖已有值）"""
    patched = []
    for key, default in SEC_FIELDS.items():
        if key == "sandbox":
            if not isinstance(cfg.get("sandbox"), dict):
                cfg["sandbox"] = default
                patched.append(key)
            elif cfg["sandbox"].get("mode") is None:
                cfg["sandbox"]["mode"] = "all"
                patched.append(key)
        elif cfg.get(key) is None:
            cfg[key] = default
            patched.append(key)
    return patched

def self_heal(dry_run=False):
    """主自愈逻辑。返回 (status, detail)"""
    if not os.path.exists(CONFIG_PATH):
        msg = f"config not found: {CONFIG_PATH}"
        log(msg)
        return ("FAIL", msg)

    # 1. 读取当前配置
    try:
        cfg = load_json(CONFIG_PATH)
    except Exception as e:
        msg = f"config parse error: {e}"
        log(msg)
        return ("FAIL", msg)

    # 2. 检查安全字段
    missing = check_security_fields(cfg)
    if missing:
        log(f"security fields missing: {missing} -> patching")
        if not dry_run:
            patched = patch_security_fields(cfg)
            save_json(CONFIG_PATH, cfg)
            log(f"patched: {patched}")
            # 同步 golden（保持三处一致）
            if os.path.exists(GOLDEN_FILE):
                gcfg = load_json(GOLDEN_FILE)
                gmissing = check_security_fields(gcfg)
                if gmissing:
                    patch_security_fields(gcfg)
                    save_json(GOLDEN_FILE, gcfg)
                    log(f"golden patched: {gmissing}")
            # 同步 Vault 根副本
            vault_copy = os.path.join(WINCLAW_HOME, "openclaw.json")
            if os.path.exists(vault_copy):
                shutil.copy2(CONFIG_PATH, vault_copy)
                log("vault-root copy synced")
            msg = f"patched missing fields: {missing}"
            return ("PATCHED", msg)
        else:
            return ("WOULD_PATCH", f"missing: {missing}")

    # 3. 与 golden 一致性检查
    if os.path.exists(GOLDEN_FILE):
        try:
            cur_hash = sha256(CONFIG_PATH)
            gol_hash = sha256(GOLDEN_FILE)
            if cur_hash != gol_hash:
                log(f"hash drift: config={cur_hash[:12]} golden={gol_hash[:12]} -> restoring from golden")
                if not dry_run:
                    shutil.copy2(GOLDEN_FILE, CONFIG_PATH)
                    # 若 golden 也缺字段则先补 golden 再恢复
                    gcfg = load_json(GOLDEN_FILE)
                    gmissing = check_security_fields(gcfg)
                    if gmissing:
                        patch_security_fields(gcfg)
                        save_json(GOLDEN_FILE, gcfg)
                        shutil.copy2(GOLDEN_FILE, CONFIG_PATH)
                        log(f"golden patched then restored: {gmissing}")
                    msg = "config restored from golden"
                    return ("RESTORED", msg)
                return ("WOULD_RESTORE", "hash drift detected")
        except Exception as e:
            msg = f"hash check error: {e}"
            log(msg)
            return ("FAIL", msg)

    log("config healthy")
    return ("OK", "config healthy")

def main():
    parser = argparse.ArgumentParser(description="WinClaw Config Self-Heal")
    parser.add_argument("--dry-run", action="store_true", help="只报告不修改")
    args = parser.parse_args()

    status, detail = self_heal(dry_run=args.dry_run)
    print(f"[fix_correct] STATUS={status} {detail}")
    if status == "FAIL":
        sys.exit(1)

if __name__ == "__main__":
    main()
