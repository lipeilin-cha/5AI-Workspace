"""Correct fix: Tavily/wecom-send-template-card 是标准 schema 顶层或正确嵌套字段"""
import json

cfg_path = r'C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\openclaw.json'
with open(cfg_path, encoding='utf-8') as f:
    cfg = json.load(f)

# 1. Tavily: 顶层字段
cfg['tavily'] = cfg.get('tavily', {})
cfg['tavily']['enabled'] = True

# 2. WeCom template card skill: skills.entries 里
cfg.setdefault('skills', {}).setdefault('entries', {})
cfg['skills']['entries']['wecom-send-template-card'] = {'enabled': True}

# 3. Ensure wecom plugin entry (standard field)  
cfg.setdefault('plugins', {}).setdefault('entries', {})
cfg['plugins']['entries']['wecom'] = {'enabled': True}

# 4. Mac skills already OK (False), verify
mac_skills = ['apple-notes','apple-reminders','things-mac','tmux']
for k in mac_skills:
    cfg['skills']['entries'][k] = {'enabled': False}

# 5. Wizard
cfg['wizard'] = cfg.get('wizard', {})
cfg['wizard']['lastRunCommand'] = 'done'

# 6. Gateway port (may or may not survive)
cfg['gateway'] = cfg.get('gateway', {})
cfg['gateway']['port'] = 18789

# 7. Exec non-standard still needs env var defense
cfg.setdefault('tools', {}).setdefault('exec', {})
cfg['tools']['exec']['security'] = 'restricted'
cfg['tools']['exec']['ask'] = 'on-miss'
cfg['tools']['deny'] = ['web_fetch']

with open(cfg_path, 'w', encoding='utf-8') as f:
    json.dump(cfg, f, indent=2, ensure_ascii=False)

print('Fixed at correct schema locations:')
print('  tavily.enabled (top-level) = True')
print('  skills.entries.wecom-send-template-card = enabled')
print('  skills.entries.Mac x4 = False')
print('  plugins.entries.wecom = enabled (will be lost without plugin)')
print('  wizard.lastRunCommand = done')
print('  gateway.port = 18789')
print('  tools.exec.security = restricted')
print('  tools.exec.ask = on-miss')
print()
print('NEXT: test restart to see what survives')
print('  tavily (top-level) and skills.entries (standard) SHOULD survive')
print('  gateway.port and tools.exec (non-standard) will likely not')
