import json

cfg_path = r'C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\openclaw.json'
with open(cfg_path, encoding='utf-8') as f:
    cfg = json.load(f)

print('keys:', sorted(cfg.keys())[:30])
print('agents count:', len(cfg.get('agents', {}).get('list', [])))
print('skills entries count:', len(cfg.get('skills', {}).get('entries', {})))
print('plugins entries:', list(cfg.get('plugins', {}).get('entries', {}).keys()))
print('channels count:', len(cfg.get('channels', [])))
print('bindings count:', len(cfg.get('bindings', [])))
for a in cfg.get('agents', {}).get('list', []):
    ad = a.get('agentDir', '?')
    print(f"  agent: {a['id']} dir={ad[:80]}")
