import os, re

base = r'D:\5AI-Workspace\合同管理库\03_合同模板'
issues = []
wd_set = set()
file_count = 0

for root, dirs, files in os.walk(base):
    dname = os.path.basename(root)
    if dname in ('归档',):
        continue
    for f in files:
        if not f.endswith('.md'):
            continue
        file_count += 1
        fp = os.path.join(root, f)
        c = open(fp, encoding='utf-8').read()
        # Find "默认X个工作日" where X is 15, 20, 25, 30 (need to be 28)
        for m in re.finditer(r'默认(\d+)个工作日', c):
            num = int(m.group(1))
            if num != 28:
                rel = fp.replace(base, '').lstrip('\\')
                issues.append(f'{rel}: 默认{num}个工作日')
                wd_set.add(num)
        # Also find payment-related "X个工作日内" near payment terms
        for m in re.finditer(r'收到乙方开具.*?(\d+)个工作', c):
            num = int(m.group(1))
            if num not in (28,):
                rel = fp.replace(base, '').lstrip('\\')
                issues.append(f'{rel}: 开票后{num}个工作日')

print(f'MD files scanned: {file_count}')
print(f'Issues found: {len(issues)}')
for i in issues:
    print(f'  {i}')
print(f'Non-28 values: {wd_set}')
