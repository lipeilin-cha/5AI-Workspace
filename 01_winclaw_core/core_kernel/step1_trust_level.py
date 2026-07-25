# Step 1: trust_level 强制写入 + 回读验证
import os
import re

root = r'C:\WinClaw_Vault\_approved'
modified = 0
verified = 0
errors = []

def verify_file(fpath):
    """回读验证 trust_level 是否存在"""
    try:
        with open(fpath, 'r', encoding='utf-8') as f:
            content = f.read()
        return 'trust_level:' in content
    except:
        return False

for dirpath, dirs, files in os.walk(root):
    for fname in files:
        if not fname.endswith('.md'):
            continue
        fpath = os.path.join(dirpath, fname)
        try:
            with open(fpath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if 'trust_level:' in content:
                continue  # 已有，跳过
            
            # 查找 YAML frontmatter
            m = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
            if m:
                fm_end = m.end()
                new_content = content[:fm_end-1] + '\ntrust_level: L1' + content[fm_end-1:]
            else:
                # 无 frontmatter，创建标准模板
                fm = '---\nid: \ntype: \nversion: v1.0\neffective_date: \ntrust_level: L1\n---\n'
                new_content = fm + content
                fm_end = 0
            
            with open(fpath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            modified += 1
            
            # 回读验证
            if verify_file(fpath):
                verified += 1
            else:
                errors.append(f'验证失败: {fpath}')
                
        except Exception as e:
            errors.append(f'写入失败: {fpath}: {e}')

print(f'=== Step 1 完成 ===')
print(f'修改: {modified}')
print(f'验证通过: {verified}')
print(f'验证失败: {len(errors)}')
if errors[:5]:
    for e in errors[:5]:
        print(f'  {e}')