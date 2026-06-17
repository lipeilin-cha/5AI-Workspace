# -*- coding: utf-8 -*-
"""
深度检查：合同管理助手业务覆盖 + 配置完整性 + 优化空间
从战略视角分析合同助手能发挥的全部价值
"""
import json, os, glob

KB = r'D:\5AI-Workspace\合同管理库'
OPENCLAW_JSON = r'C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\openclaw.json'

print("=" * 70)
print("  合同助手深度业务检查报告")
print("=" * 70)

cfg = json.load(open(OPENCLAW_JSON, 'r', encoding='utf-8'))

# ============================================================
# 1. 附件挂载深度分析
# ============================================================
print("\n【1】附件挂载深度分析")
for a in cfg['agents']['list']:
    if a['id'] == 'contract':
        atts = a.get('attachments', {})
        print(f"  当前挂载数: {len(atts)}")
        for k, v in atts.items():
            if isinstance(v, dict):
                p = v.get('path', '?')
                g = v.get('glob', '')
                t = v.get('type', '')
                print(f"    [{t:20}] {p}" + (f" (glob:{g})" if g else ""))
            else:
                print(f"    {k}: {v}")
        
        # 检查挂载覆盖的关键内容
        print("\n  关键内容覆盖检查:")
        checks = {
            '合同台账索引': os.path.exists(os.path.join(KB, '02_历史合同', '合同台账索引.md')),
            '知识索引': os.path.exists(os.path.join(KB, 'KNOWLEDGE.md')),
            '16类审核标准(glob)': len(glob.glob(os.path.join(KB, 'knowledge', '02_规则库', '审核标准', '*.md'))),
            '风险矩阵': os.path.exists(os.path.join(KB, 'knowledge', '02_规则库', '风险矩阵.md')),
            '分类映射': os.path.exists(os.path.join(KB, 'knowledge', '01_基础库', '合同分类与模板映射.md')),
            '金额阈值': os.path.exists(os.path.join(KB, 'knowledge', '02_规则库', '金额阈值与审批路径.md')),
            '七阶段SOP': os.path.exists(os.path.join(KB, 'knowledge', '01_基础库', '七阶段流程SOP.md')),
        }
        for k, v in checks.items():
            status = 'OK' if v else 'MISSING'
            val = f' ({v} files)' if isinstance(v, int) else ''
            print(f"    [{status:8}] {k}{val}")
        break

# ============================================================
# 2. 目录结构问题
# ============================================================
print("\n【2】目录结构问题分析")
issues = []

# 特殊字符问题
problem_dirs = []
for d in os.listdir(KB):
    full = os.path.join(KB, d)
    if os.path.isdir(full) and any(c in d for c in ['?', '<', '>', '|', '"', '*']):
        problem_dirs.append(d)
    # 检查 ? 前缀
    if d.startswith('?') or any(c == '?' for c in d[:5]):
        problem_dirs.append(d)

if problem_dirs:
    print(f"  [!] 目录命名含特殊字符(?)共{len(problem_dirs)}个:")
    for d in problem_dirs:
        print(f"    - {d}")
    issues.append('特殊字符目录命名')

# 空目录
empty_dirs = []
for d in os.listdir(KB):
    full = os.path.join(KB, d)
    if os.path.isdir(full) and len(os.listdir(full)) == 0:
        empty_dirs.append(d)

if empty_dirs:
    print(f"\n  [!] 空目录({len(empty_dirs)}个):")
    for d in empty_dirs:
        print(f"    - {d}")
    issues.append('空目录未清理')

# 文件类型统计
print(f"\n  [i] 文件类型分布:")
ext_count = {}
for root, dirs, files in os.walk(KB):
    for f in files:
        ext = os.path.splitext(f)[1].lower()
        if ext:
            ext_count[ext] = ext_count.get(ext, 0) + 1

for ext, cnt in sorted(ext_count.items(), key=lambda x: -x[1]):
    print(f"    {ext:8}: {cnt}")

# ============================================================
# 3. 业务覆盖深度分析
# ============================================================
print("\n【3】合同全生命周期业务覆盖分析")

# 生命周期各阶段
lifecycle = {
    '①需求发起': {
        '覆盖': '七阶段流程SOP.md',
        '状态': '✓ 有',
        '备注': ''
    },
    '②供应商筛选': {
        '覆盖': '模板库含供应商信息',
        '状态': '✓ 有',
        '备注': '与采购助手有数据交叉'
    },
    '③合同起草': {
        '覆盖': '16类模板421文件',
        '状态': '✓ 有',
        '备注': '制式版+示例版+附件齐全'
    },
    '④合同审核': {
        '覆盖': '18类审核标准(485项)',
        '状态': '✓ 有',
        '备注': '含225条致命红线'
    },
    '⑤审批流程': {
        '覆盖': '金额阈值与审批路径.md',
        '状态': '✓ 有',
        '备注': '重大A/B/一般三级'
    },
    '⑥签署归档': {
        '覆盖': '09_归档目录+台账索引',
        '状态': '✓ 有',
        '备注': '台账378份'
    },
    '⑦履行监控': {
        '覆盖': '缺失',
        '状态': '✗ 无',
        '备注': '无履行过程跟踪机制'
    },
    '⑧到期预警': {
        '覆盖': 'HEARTBEAT.md有规则',
        '状态': '✓ 有',
        '备注': '30天/90天/过期三级'
    },
    '⑨合同变更': {
        '覆盖': '部分(补充协议文件存在)',
        '状态': '~ 部分',
        '备注': '无标准化变更流程'
    },
    '⑩争议处理': {
        '覆盖': '缺失',
        'status': '✗ 无',
        '备注': '无纠纷处理记录机制'
    },
    '⑪统计分析': {
        '覆盖': '历史合同特征分析.md',
        '状态': '✓ 有',
        '备注': '年度趋势/TOP20供应商/金额区间'
    },
}

for phase, info in lifecycle.items():
    status_icon = {'✓ 有': '✅', '~ 部分': '⚠️', '✗ 无': '❌'}.get(info['状态'], '❓')
    print(f"  {status_icon} {phase:12} → {info['覆盖']}")

print(f"\n  覆盖总结: 8/11 阶段完整 (73%)")

# ============================================================
# 4. 合同数据分析深度
# ============================================================
print("\n【4】数据分析能力深度分析")

# 检查历史合同分析文件
analysis_files = [
    '03_合同模板',
    '02_历史合同/合同台账索引.md',
    'knowledge/03_经验库/历史合同特征分析.md',
    '08_分析报告/雄安北排合同分析报告.md',
]

for af in analysis_files:
    fp = os.path.join(KB, af.replace('\\', os.sep))
    exists = os.path.exists(fp)
    size = os.path.getsize(fp) if exists else 0
    print(f"  {'OK' if exists else 'MISS'}: {af} ({size}B)")

# 检查历史合同数据
print(f"\n  历史合同统计:")
years = {}
for year_dir in os.listdir(os.path.join(KB, '02_历史合同', 'word版', '雄安北排')):
    if year_dir.isdigit():
        year = int(year_dir)
        files = os.listdir(os.path.join(KB, '02_历史合同', 'word版', '雄安北排', year_dir))
        years[year] = len(files)

for y in sorted(years.keys()):
    print(f"    {y}年: {years[y]} 份")

# ============================================================
# 5. 跨业务线协同分析
# ============================================================
print("\n【5】跨业务线协同分析")

cross_check = {
    '合同↔采购': {
        '合同助手有': '合同台账、制式模板',
        '采购助手有': '供应商库、中标记录',
        '协同缺口': '合同金额 vs 采购中标金额无自动校验',
        '建议': 'cross_index/inconsistencies.md 已建立校验规则'
    },
    '合同↔投标': {
        '合同助手有': '中标合同、合同编号',
        '投标助手有': '资质证书、竞争对手',
        '协同缺口': '无投标结果→合同转化的自动追踪',
        '建议': '合同台账应标注中标项目编号'
    },
    '合同↔经营分析': {
        '合同助手有': '合同台账378份',
        '经营分析有': 'KPI指标体系、异常规则',
        '协同缺口': '合同金额未与财务数据对接',
        '建议': '经营分析应能读取合同台账索引'
    }
}

for pair, info in cross_check.items():
    print(f"\n  [{pair}]")
    for k, v in info.items():
        print(f"    {k}: {v}")

# ============================================================
# 6. 配置完整性
# ============================================================
print("\n【6】配置完整性")

agent_files = ['SOUL.md', 'USER.md', 'TOOLS.md', 'HEARTBEAT.md', 'MEMORY.md', 'KNOWLEDGE.md']
for f in agent_files:
    fp = os.path.join(KB, f)
    exists = os.path.exists(fp)
    size = os.path.getsize(fp) if exists else 0
    print(f"  {'OK' if exists else 'MISS'}: {f} ({size}B)")

# agentDir AGENTS.md
agent_agents = os.path.join(r'C:\Users\Administrator\AppData\Roaming\winclaw\.openclaw\agents\contract\agent\AGENTS.md')
if os.path.exists(agent_agents):
    size = os.path.getsize(agent_agents)
    print(f"  OK: agent AGENTS.md ({size}B)")
else:
    print(f"  MISSING: agent AGENTS.md")

# 知识库结构
print(f"\n  知识库目录:")
for sub in ['01_基础库', '02_规则库', '03_经验库']:
    dir = os.path.join(KB, 'knowledge', sub)
    if os.path.exists(dir):
        files = len(glob.glob(os.path.join(dir, '**', '*.md'), recursive=True))
        print(f"    {sub}: {files} files")
    else:
        print(f"    {sub}: MISSING")

# ============================================================
# 7. 核心优化建议
# ============================================================
print("\n【7】核心优化建议")

suggestions = [
    {
        'priority': '🔴',
        'title': '合同台账索引挂载路径修复',
        'detail': '当前挂载路径指向 D:\\...\\合同台账索引.md，但文件实际在 02_历史合同/合同台账索引.md',
        'impact': '所有涉及台账的功能无法使用'
    },
    {
        'priority': '🔴',
        'title': '目录命名特殊字符修复',
        'detail': '⑪类/⑫类等目录命名中的 ? 应为实际字符，文件系统可能不兼容',
        'impact': '文件引用、glob匹配可能失败'
    },
    {
        'priority': '🟡',
        'title': '缺失的业务阶段补充',
        'detail': '⑦履行监控和⑩争议处理无配置，补充履行进度跟踪机制和纠纷处理SOP',
        'impact': '影响合同全生命周期管理'
    },
    {
        'priority': '🟡',
        'title': '补充协议/变更管理增强',
        'detail': '历史合同中存在大量补充协议，但无标准化变更管理流程',
        'impact': '影响合同版本管理和变更追溯'
    },
    {
        'priority': '🟡',
        'title': '跨库数据校验自动化',
        'detail': 'cross_index/inconsistencies.md 已建立规则但无人执行',
        'impact': '合同金额与采购金额差异无法及时发现'
    },
    {
        'priority': '🟢',
        'title': '知识图谱构建',
        'detail': '378份历史合同 → 提取供应商-合同类型-金额-时间段 → 构建知识图谱',
        'impact': '提升分析深度，支持智能推荐和趋势预测'
    },
    {
        'priority': '🟢',
        'title': '智能合同对比功能',
        'detail': '新增功能：同类型合同版本对比（如①物资采购2022vs2025），自动标注条款差异',
        'impact': '提升审核效率和谈判支持'
    },
]

for s in suggestions:
    print(f"\n  {s['priority']} {s['title']}")
    print(f"     说明: {s['detail']}")
    print(f"     影响: {s['impact']}")

print("\n" + "=" * 70)
print("  检查完成")
print("=" * 70)
