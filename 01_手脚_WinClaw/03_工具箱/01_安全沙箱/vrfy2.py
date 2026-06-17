import json, os

cfg_path = r'C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\openclaw.json'
with open(cfg_path, encoding='utf-8') as f:
    cfg = json.load(f)

results = []

# 1. WeCom plugin (目录存在才是真正的OK)
ext = r'C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\extensions'
wecom_dir = os.path.join(ext, 'wecom')
wecom_dir_ok = os.path.isdir(wecom_dir)
we = cfg.get('plugins', {}).get('entries', {}).get('wecom', {})
results.append(('WeCom 插件', 'OK' if wecom_dir_ok and we.get('enabled') else 'SKIP 已删除（用IM调用）'))

# 2. WeCom channels
chs = [c for c in cfg.get('channels', []) if isinstance(c, dict) and c.get('provider') == 'wecom']
results.append(('WeCom 频道', f'OK {len(chs)}/5' if len(chs) == 5 else f'FAIL {len(chs)}/5'))

# 3. WeCom bindings
target_agents = {'main', 'contract', 'purchase', 'bid', 'analysis'}
bds = cfg.get('bindings', [])
bd_agents = {b.get('agentId') for b in bds if isinstance(b, dict)}
results.append(('WeCom 绑定', f'OK {len(target_agents & bd_agents)}/5' if target_agents.issubset(bd_agents) else f'FAIL {len(target_agents & bd_agents)}/5'))

# 4. exec security
t = cfg.get('tools', {})
e = t.get('exec', {})
results.append(('exec.security', 'OK restricted' if e.get('security') == 'restricted' else f'FAIL {e.get("security", "missing")}'))
results.append(('exec.ask', 'OK on-miss' if e.get('ask') == 'on-miss' else f'FAIL {e.get("ask", "missing")}'))

# 5. env keys
env = cfg.get('env', {})
ks = [k for k in env if any(x in k.upper() for x in ('KEY', 'SECRET', 'TOKEN', 'API'))]
results.append(('环境变量密钥', 'OK 0个明文' if not ks else f'FAIL {len(ks)}个泄露: {", ".join(ks[:3])}'))

# 6. Mac skills
sk = cfg.get('skills', {}).get('entries', {})
mac = ['apple-notes', 'apple-reminders', 'things-mac', 'tmux']
enabled_mac = [m for m in mac if sk.get(m, {}).get('enabled', False)]
results.append(('Mac 技能', 'OK 4个全禁用' if not enabled_mac else f'FAIL {len(enabled_mac)}个启用: {", ".join(enabled_mac)}'))

# 7. Ghost agents
agents = cfg.get('agents', {}).get('list', [])
ghosts = [a['id'] for a in agents if a['id'] in ('agent-3', 'agent-4', 'agent-19', 'agent-20', 'agent-21', 'agent-22')]
results.append(('Ghost agents', 'OK 0个' if not ghosts else f'FAIL {len(ghosts)}个: {", ".join(ghosts)}'))

# 8. Cron
jobs_path = r'C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\cron\jobs.json'
with open(jobs_path, encoding='utf-8') as f:
    raw = json.load(f)
jobs = raw if isinstance(raw, list) else raw.get('jobs', raw.get('entries', []))
enabled_jobs = sum(1 for j in jobs if isinstance(j, dict) and j.get('enabled', False))
results.append(('Cron jobs', f'OK {enabled_jobs}/{len(jobs)} 启用' if len(jobs) > 0 else 'FAIL'))

# 9. Tavily
tav = cfg.get('tavily', {})
results.append(('Tavily', 'OK enabled' if tav.get('enabled') else 'FAIL disabled'))

# 10. wizard
wiz = cfg.get('wizard', {}).get('lastRunCommand')
results.append(('wizard状态', 'OK done' if wiz == 'done' else f'FAIL {wiz}'))

# 11. Gateway port
gw = cfg.get('gateway', {})
results.append(('gateway.port', 'OK 18789' if gw.get('port') == 18789 else f'FAIL {gw.get("port", "missing")}'))

# 12. WeCom template-card
tc = sk.get('wecom-send-template-card', {}).get('enabled')
results.append(('企微模板卡片', 'OK enabled' if tc else f'FAIL {tc if tc is False else "missing"}'))

print('=== WinClaw 重启后状态 ===')
for name, status in results:
    mark = '[OK]' if status.startswith('OK') else '[!!]'
    print(f'  {mark} {name:18s} {status}')

print(f'\n  WeCom 插件目录: {"存在" if wecom_dir_ok else "已删除（IM调用替代）"}')

pass_count = sum(1 for _, s in results if s.startswith('OK') or s.startswith('SKIP'))
total = len(results)
print(f'\n  通过: {pass_count}/{total}')
