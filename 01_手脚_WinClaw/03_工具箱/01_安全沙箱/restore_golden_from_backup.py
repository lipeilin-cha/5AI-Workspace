#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
restore_golden_from_backup.py — 从备份中选取最新 OK 状态文件作为 golden
"""
import json, os, shutil, time
from pathlib import Path

CONFIG_DIR = Path(os.path.expandvars(
    r"C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw"
))
GOLDEN_PATH = CONFIG_DIR / "openclaw.golden.json"
BACKUP_DIR = CONFIG_DIR / "backups"

def is_good(cfg):
    """检查配置是否 OK"""
    sec = cfg.get('tools', {}).get('exec', {}).get('security')
    tav = cfg.get('tavily', {}).get('enabled')
    provs = len(cfg.get('models', {}).get('providers', {}))
    agents = len(cfg.get('agents', {}).get('list', []))
    return (sec == 'restricted' and 
            tav == True and 
            provs == 6 and 
            agents == 5)

def main():
    print("=== 扫描备份文件 ===")
    
    # 收集所有备份文件
    backups = []
    for f in sorted(BACKUP_DIR.glob('openclaw.*.json')):
        try:
            cfg = json.load(open(f, 'r', encoding='utf-8'))
            mtime = f.stat().st_mtime
            ok = is_good(cfg)
            backups.append({
                'path': f,
                'mtime': mtime,
                'name': f.name,
                'ok': ok
            })
            status = 'OK' if ok else 'BAD'
            sec = cfg.get('tools', {}).get('exec', {}).get('security', 'MISSING')
            tav = cfg.get('tavily', {}).get('enabled', 'MISSING')
            provs = len(cfg.get('models', {}).get('providers', {}))
            agents = len(cfg.get('agents', {}).get('list', []))
            print(f"  {f.name} [{status}] sec={sec} tav={tav} provs={provs} agents={agents}")
        except Exception as e:
            print(f"  {f.name} [ERROR] {e}")

    # 按时间排序，取最新的 OK 文件
    ok_backups = [b for b in backups if b['ok']]
    if ok_backups:
        best = max(ok_backups, key=lambda x: x['mtime'])
        print(f"\n=== 选取最新 OK 备份: {best['name']} ===")
        shutil.copy2(best['path'], GOLDEN_PATH)
        print(f"✅ 已更新 golden 镜像: {GOLDEN_PATH}")
        
        # 验证
        cfg = json.load(open(GOLDEN_PATH, 'r', encoding='utf-8'))
        print(f"Golden exec.security: {cfg.get('tools',{}).get('exec',{}).get('security')}")
        print(f"Golden tavily.enabled: {cfg.get('tavily',{}).get('enabled')}")
        print(f"Golden providers: {len(cfg.get('models',{}).get('providers',{}))}")
        print(f"Golden agents: {len(cfg.get('agents',{}).get('list',[]))}")
    else:
        print("❌ 没有找到 OK 状态的备份文件")
        return

if __name__ == '__main__':
    main()
