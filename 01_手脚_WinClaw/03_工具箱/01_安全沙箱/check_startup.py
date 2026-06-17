import os, subprocess

# 检查环境变量
for var in ['OPENCLAW_AUTO_REPAIR', 'OPENCLAW_AUTO_DOCTOR', 'OPENCLAW_NO_DOCTOR', 'OPENCLAW_SKIP_DOCTOR']:
    val = os.environ.get(var, 'NOT SET')
    print(f'{var} = {val}')

# wmic 查 WinClaw 命令行
cmd = 'wmic process where "name=\'WinClaw.exe\'" get CommandLine'
result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
print('\nWinClaw cmdline:')
print(result.stdout[:500] if result.stdout else 'not found')
