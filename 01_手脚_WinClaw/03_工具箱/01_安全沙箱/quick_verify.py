import json, os

cfg_path = r'C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\openclaw.json'
with open(cfg_path, encoding='utf-8') as f:
    cfg = json.load(f)

pe = cfg.get('plugins', {}).get('entries', {})
w = pe.get('wecom', pe.get('wecom-openclaw-plugin', {}))
print('wecom plugin:', json.dumps(w, ensure_ascii=False)[:200])

chs = cfg.get('channels', [])
wc = [c for c in chs if isinstance(c, dict) and c.get('provider') == 'wecom']
print('WeCom channels:', len(wc))

bds = cfg.get('bindings', [])
ab = [b.get('agentId') for b in bds if isinstance(b, dict)]
targets = set(['main', 'contract', 'purchase', 'bid', 'analysis'])
print('bindings agents:', set(ab) & targets)

agents = cfg.get('agents', {}).get('list', [])
ghosts = [a['id'] for a in agents if a['id'] in ('agent-3', 'agent-4', 'agent-19', 'agent-20', 'agent-21', 'agent-22')]
print('ghost agents:', ghosts)

t = cfg.get('tools', {})
e = t.get('exec', {})
sec = e.get('security')
ask = e.get('ask')
deny = t.get('deny')
print('exec.security:', sec, '| exec.ask:', ask, '| deny:', deny)

env = cfg.get('env', {})
ks = [k for k in env if 'KEY' in k or 'SECRET' in k or 'TOKEN' in k]
print('env keys:', ks[:3] if ks else 'NONE')

lrc = cfg.get('wizard', {}).get('lastRunCommand')
print('wizard:', lrc)

# Mac skills
sk = cfg.get('skills', {}).get('entries', {})
ms = {m: sk.get(m, {}).get('enabled', '?') for m in ['apple-notes', 'apple-reminders', 'things-mac', 'tmux']}
print('Mac skills:', ms)

print()
print('--- VERDICT ---')
issues = 0
if not w.get('enabled'):
    print('FAIL: wecom plugin not enabled')
    issues += 1
if len(wc) != 5:
    print(f'FAIL: WeCom channels={len(wc)} (need 5)')
    issues += 1
if not targets.issubset(set(ab)):
    print(f'FAIL: bindings missing agents')
    issues += 1
if ghosts:
    print(f'FAIL: ghost agents={ghosts}')
    issues += 1
if sec != 'restricted':
    print(f'FAIL: exec.security={sec}')
    issues += 1
if ask != 'on-miss':
    print(f'FAIL: exec.ask={ask}')
    issues += 1
if ks:
    print(f'FAIL: env has keys={ks}')
    issues += 1
if issues == 0:
    print('ALL CHECKS PASSED')
else:
    print(f'{issues} failures')
