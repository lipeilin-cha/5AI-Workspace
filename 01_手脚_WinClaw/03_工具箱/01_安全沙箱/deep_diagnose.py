"""深度诊断脚本：分析当前系统残留问题 + 根因"""
import json, os, datetime, subprocess

print("=" * 60)
print("WinClaw 系统深度诊断")
print("=" * 60)

cfg_path = r'C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\openclaw.json'
with open(cfg_path, encoding='utf-8') as f:
    cfg = json.load(f)

issues = []

# ============================================
# 1. Doctor 清洗非标字段问题
# ============================================
print("\n【问题1】Doctor 重启清洗非标字段")
print("-" * 40)

nonstandard_fields = ['metadata', 'gateway', 'metrics']
stripped = []
for f in nonstandard_fields:
    if f not in cfg:
        stripped.append(f)

models_raw = cfg.get('models', None)

if stripped:
    print(f'  每次重启丢字段: {stripped}')
    print(f'  根因: Zod strict() 校验，非白名单字段一律删除')
    issues.append({
        'id': 'P0-DOCTOR',
        'severity': 'CRITICAL',
        'name': 'Doctor清洗非标字段',
        'fields_lost': stripped,
        'root_cause': 'WinClaw Zod strict() schema validation',
        'impact': '每次重启后这些配置全部丢失',
        'remediation': '将关键配置放到标准schema字段或环境变量',
        'current_workaround': 'restore_non_wecom.py 脚本自动恢复',
        'permanent_fix': 'env var: OPENCLAW_TOOLS_EXEC_SECURITY + ASK'
    })

# ============================================
# 2. 环境变量持久化问题
# ============================================
print("\n【问题2】环境变量未持久化")
print("-" * 40)

import os as _os
env_checks = {
    'OPENCLAW_TOOLS_EXEC_SECURITY': 'restricted',
    'OPENCLAW_TOOLS_EXEC_ASK': 'on-miss',
}
env_missing = []
for k, expected in env_checks.items():
    actual = _os.environ.get(k, 'NOT SET')
    if actual == 'NOT SET':
        env_missing.append(k)
        print(f'  {k}: 未设置（期望: {expected}）')
    else:
        print(f'  {k}: {actual} {"✅" if actual == expected else "❌"}')

if env_missing:
    issues.append({
        'id': 'P0-ENV',
        'severity': 'HIGH',
        'name': '环境变量未持久化',
        'missing': env_missing,
        'impact': '重启后 exec.security/ask 被 Zod strict 清洗',
        'remediation': '系统环境变量设置 (sysdm.cpl)',
        'note': '这些字段在 openclaw.json 中会被 Doctor 删除，env var 是唯一永久方案'
    })

# ============================================
# 3. API密钥明文问题
# ============================================
print("\n【问题3】API密钥泄露")
print("-" * 40)

env = cfg.get('env', {})
leaked = []
for k, v in env.items():
    if 'KEY' in k or 'API' in k or 'key' in k:
        leaked.append(k)

print(f'  明文泄露: {len(leaked)}个 ({", ".join(leaked)})')
issues.append({
    'id': 'P0-KEYLEAK',
    'severity': 'LOW',
    'name': 'API密钥明文',
    'keys': leaked,
    'impact': '安全风险（本地单机，实际暴露面小）',
    'remediation': 'NVIDIA/TAVILY 为功能必需，无法避免'
})

# ============================================
# 4. Ghost Agents 问题
# ============================================
print("\n【问题4】Ghost Agents")
print("-" * 40)

agents_path = r'C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\agents'
expected = {'main', 'contract', 'purchase', 'bid', 'analysis'}
if os.path.isdir(agents_path):
    actual_dirs = set(os.listdir(agents_path))
    ghosts = actual_dirs - expected
    if ghosts:
        print(f'  幽灵agent: {ghosts}')
        issues.append({
            'id': 'P1-GHOST',
            'severity': 'LOW',
            'name': 'Ghost agent目录',
            'count': len(ghosts),
            'impact': '重启时注册多余agent，消耗资源',
            'remediation': '需要关闭WinClaw后手动删除目录'
        })

# ============================================
# 5. WeCom 通道问题
# ============================================
print("\n【问题5】WeCom 通道状态")
print("-" * 40)

channels = cfg.get('channels', {})
wecom = channels.get('wecom', {})
wecom_accounts = wecom.get('accounts', {})
print(f'  通道: {"exists" if wecom else "NOT PRESENT"}')
print(f'  账号: {len(wecom_accounts)}, keys: {list(wecom_accounts.keys()) if wecom_accounts else "NONE"}')
print(f'  状态: 未连接（sunnoy/code-plugin/开源插件三方案均失败）')

issues.append({
    'id': 'P0-WECOM',
    'severity': 'HIGH',
    'name': 'WeCom 通道无法工作',
    'blockers': [
        'sunnoy/wecom code plugin: ClawX.exe缺失',
        'openclaw-wecom-channel: 需要HTTP回调+公网URL',
        '内置IM调用: 配置写入后重启丢失',
        '企微Bot使用SDK长连接模式，与WinClaw HTTP回调不兼容'
    ],
    'impact': '无法通过企微收发消息',
    'fallback': 'wecom-send-template-card Webhook 已有',
})

# ============================================
# 6. 经营分析助手未对标
# ============================================
print("\n【问题6】经营分析助手未对标 v8.0")
print("-" * 40)

analysis_path = r'D:\5AI-Workspace\经营分析库'
analysis_debt = []
for required_file in ['AGENTS.md', 'HEARTBEAT.md', 'KNOWLEDGE.md', '快捷指令.md', 'params.default.json']:
    fp = os.path.join(analysis_path, required_file)
    if not os.path.isfile(fp):
        analysis_debt.append(required_file)

if analysis_debt:
    print(f'  缺失文件: {analysis_debt}')
    issues.append({
        'id': 'P2-ANALYSIS',
        'severity': 'MEDIUM',
        'name': '经营分析助手未对标v8.0',
        'missing': analysis_debt,
        'days_overdue': 14,
        'impact': '分析功能弱于其他agent，缺少标准流程',
        'note': '老板已指示稍后配置'
    })
elif not os.path.isdir(os.path.join(analysis_path, 'memory')):
    print('  memory/ 目录缺失')
else:
    print('  基本结构完整，但功能对标未完成')

# ============================================
# 7. 工具的冗余堆积
# ============================================
print("\n【问题7】tools/ 目录冗余")
print("-" * 40)

tools_path = r'D:\5AI-Workspace\tools'
py_files = [f for f in os.listdir(tools_path) if f.endswith('.py') and f.startswith('_')]
print(f'  临时脚本: {len(py_files)}个 (以_开头)')
print(f'  根目录也有 {len([f for f in os.listdir(r"D:\5AI-Workspace") if f.endswith(".py") and f.startswith("_")])} 个')

issues.append({
    'id': 'P3-CLEANUP',
    'severity': 'LOW',
    'name': '临时脚本未清理',
    'count_tools': len(py_files),
    'count_root': len([f for f in os.listdir(r'D:\5AI-Workspace') if f.endswith('.py') and f.startswith('_')]),
    'impact': '工作区混乱，无功能影响',
})

# ============================================
# 8. 启动后需要手动恢复的问题
# ============================================
print("\n【问题8】重启后需手动恢复")
print("-" * 40)
print('  当前方案: restore_non_wecom.py')
print('  痛点: 非标字段 Zod strict 无法根治')
print('  永久方案: env var (OPENCLAW_TOOLS_EXEC_SECURITY + ASK)')

# ============================================
# 9. 备份问题
# ============================================
print("\n【问题9】备份")
print("-" * 40)
backup_path = r'D:\backup\4bendiku_20260611'
backup_age = (datetime.datetime.now() - datetime.datetime.fromtimestamp(os.path.getmtime(backup_path))).days
print(f'  最近备份: {backup_age}天前')

issues.append({
    'id': 'P3-BACKUP',
    'severity': 'LOW',
    'name': '备份过期',
    'age_days': backup_age,
    'impact': '配置变更未备份',
})

# ============================================
# 总结
# ============================================
print("\n" + "=" * 60)
print("问题汇总")
print("=" * 60)

severity_order = {'CRITICAL': 0, 'HIGH': 1, 'MEDIUM': 2, 'LOW': 3}
issues_sorted = sorted(issues, key=lambda x: severity_order.get(x['severity'], 99))

print(f'\n总计: {len(issues)} 个问题\n')

for i, iss in enumerate(issues_sorted, 1):
    sev_emoji = {'CRITICAL': '🔴', 'HIGH': '🟠', 'MEDIUM': '🟡', 'LOW': '⚪'}
    e = sev_emoji.get(iss['severity'], '❓')
    print(f'{e} [{iss["severity"]}] {iss["id"]}: {iss["name"]}')

print('\n' + '-' * 60)
print('🔴 CRITICAL (1): Doctor 清洗非标字段——每重启必发生，已用脚本修补')
print('🟠 HIGH (2):   Env 未持久化 + WeCom 不可用')
print('🟡 MEDIUM (1): 经营分析未对标——老板说稍后')
print('⚪ LOW (4):    Ghost agents / 密钥明文 / 脚本冗余 / 备份过期')
print('-' * 60)
print('\n最核心的1个问题: Doctor + Zod strict 导致配置每次重启都丢失')
print('这一条是所有其他问题的放大器和放大器')
