# M1 最终修复 - Step 1: trust_level, Step 2: version, Step 3: ID-Type 一致性
import os
import re

root = r'C:\WinClaw_Vault\_approved'
stats = {'step1_mod': 0, 'step1_ver': 0, 'step2_mod': 0, 'step2_ver': 0, 'step3_fixed': 0, 'step3_skipped': 0}

# === Step 1: trust_level 强制写入 ===
def verify_file(fpath):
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
                continue
            m = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
            if m:
                fm_end = m.end()
                new_content = content[:fm_end-1] + '\ntrust_level: L1' + content[fm_end-1:]
            else:
                fm = '---\nid: \ntype: \nversion: v1.0\neffective_date: \ntrust_level: L1\n---\n'
                new_content = fm + content
            with open(fpath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            stats['step1_mod'] += 1
            if verify_file(fpath):
                stats['step1_ver'] += 1
        except Exception as e:
            pass

# === Step 2: version 补全 ===
for dirpath, dirs, files in os.walk(root):
    for fname in files:
        if not fname.endswith('.md'):
            continue
        fpath = os.path.join(dirpath, fname)
        try:
            with open(fpath, 'r', encoding='utf-8') as f:
                content = f.read()
            m = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
            if m:
                fm = m.group(1)
                if 'version:' not in fm:
                    fm_end = m.end()
                    new_content = content[:fm_end-1] + '\nversion: "1.0"' + content[fm_end-1:]
                    with open(fpath, 'w', encoding='utf-8') as f:
                        f.write(new_content)
                    stats['step2_mod'] += 1
                    # 回读验证
                    with open(fpath, 'r', encoding='utf-8') as f:
                        new_content = f.read()
                    if 'version:' in new_content:
                        stats['step2_ver'] += 1
        except:
            pass

# === Step 3: ID-Type 一致性修复 ===
# 关键词 → type 映射
keyword_type_map = {
    'rule': ['定义', '规则', '标准', '阈值', '模型', '评分标准', '审核标准', '合规', '风险矩阵', '风险预警', '控制价', '决策树', '权重模型', '比对', '监测', '自动监测', '映射', '字段定义', '编码体系', '清单', '校验', '对照表', '核查清单', '参数', '指数', '预警', '映射', '审计'],
    'entity': ['公司', '供应商', '画像', '台账', '名录', '清单', '档案', '资质', '许可', '证书', '荣誉', '人员', '团队', '伙伴', '联合体'],
    'reg': ['法律', '法规', '条例', '办法', '规定', '规范', '指示', '通知', '决定'],
    'sop': ['SOP', '流程', '工作流', '步骤', '程序', '操作指南', '指南'],
    'case': ['案例', '教训', '经验', 'FAQ', '常见问题', '成功', '失败', '复盘', '分析库', '数据库', '手册', '急救'],
    'template': ['模板', '框架', '格式', '封面', '目录', '偏离表', '承诺书', '报告标准'],
    'doc': ['报告', '索引', '说明', '分析', '调研', '对比', '知识图谱', '桥接表', '概览', '映射', '摘要', '趋势', '预测'],
}

def classify_file(fname, content):
    """根据文件名和内容判断 type"""
    text = fname + content[:5000]  # 文件名 + 内容前5000字符
    
    for t, keywords in keyword_type_map.items():
        for kw in keywords:
            if kw in text:
                return t
    return 'doc'  # 默认

# 先读取所有文件做分类
all_files = []
for dirpath, dirs, files in os.walk(root):
    for fname in files:
        if not fname.endswith('.md'):
            continue
        fpath = os.path.join(dirpath, fname)
        try:
            with open(fpath, 'r', encoding='utf-8') as f:
                content = f.read()
            all_files.append((fpath, fname, content))
        except:
            pass

fixed = 0
skipped = 0
domains = {
    'contract_mgmt': 'contract',
    'procurement': 'purchase',
    'bidding': 'bid',
    'finance': 'finance'
}

sub_dir_map = {
    '01_基础库': 'entity',
    '02_规则库': 'rule',
    '03_经验库': 'case',
    '04_模板': 'template',
    '05_制度法规': 'reg'
}

for fpath, fname, content in all_files:
    try:
        m = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
        if not m:
            skipped += 1
            continue
        
        fm = m.group(1)
        fm_end = m.end()
        
        # 提取当前 id 和 type
        current_id = ''
        current_type = ''
        id_line = None
        type_line = None
        
        for i, line in enumerate(fm.split('\n')):
            if line.startswith('id:'):
                current_id = line.replace('id:', '').strip().strip('"').strip("'")
                id_line = i
            if line.startswith('type:'):
                current_type = line.replace('type:', '').strip().strip('"').strip("'")
                type_line = i
        
        if not current_type or not current_id:
            skipped += 1
            continue
        
        # 判断正确类型
        rel_path = os.path.relpath(fpath, root)
        parts = rel_path.split(os.sep)
        domain = parts[0] if parts else 'other'
        sub_dir = parts[1] if len(parts) > 1 else ''
        
        # 先按子目录推断基础类型
        if sub_dir in sub_dir_map:
            expected_type = sub_dir_map[sub_dir]
        else:
            expected_type = classify_file(fname, content)
        
        # 如果 type 和当前一致，跳过
        if current_type == expected_type:
            # 但 id 前缀可能不对，需要修正
            domain_code = domains.get(domain, domain)
            # 检查 id 前缀
            id_prefix = current_id.split('-')[0] if '-' in current_id else current_id
            if id_prefix not in ['entity', 'rule', 'case', 'template', 'reg', 'sop', 'doc', 'knowledge', 'knowledge']:
                # 需要修复 id
                new_id = f'{expected_type}-{current_id}'
                new_fm = fm
                if id_line is not None:
                    lines = fm.split('\n')
                    lines[id_line] = f'id: {new_id}'
                    new_fm = '\n'.join(lines)
                new_content = content[:m.start()] + new_fm + '\n---\n' + content[m.end():]
                with open(fpath, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                fixed += 1
            continue
        
        # 需要修正 type
        lines = fm.split('\n')
        if type_line is not None:
            lines[type_line] = f'type: {expected_type}'
        new_fm = '\n'.join(lines)
        
        # 同步修正 id 前缀
        domain_code = domains.get(domain, domain)
        id_prefix = current_id.split('-')[0] if '-' in current_id else current_id
        if id_prefix in ['entity', 'rule', 'case', 'template', 'reg', 'sop', 'doc']:
            if id_prefix != expected_type:
                new_id = f'{expected_type}-{current_id[len(id_prefix):]}' if len(current_id) > len(id_prefix) else f'{expected_type}-{current_id}'
                if id_line is not None:
                    lines[id_line] = f'id: {new_id}'
                    new_fm = '\n'.join(lines)
        
        new_content = content[:m.start()] + new_fm + '\n---\n' + content[m.end():]
        with open(fpath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        fixed += 1
        
    except Exception as e:
        skipped += 1

print(f'=== Step 3 完成 ===')
print(f'修正: {fixed}')
print(f'跳过: {skipped}')

print(f'\n=== 总结果 ===')
print(f'Step 1 修改: {stats["step1_mod"]}, 验证: {stats["step1_ver"]}')
print(f'Step 2 修改: {stats["step2_mod"]}, 验证: {stats["step2_ver"]}')
print(f'Step 3 修正: {fixed}, 跳过: {skipped}')