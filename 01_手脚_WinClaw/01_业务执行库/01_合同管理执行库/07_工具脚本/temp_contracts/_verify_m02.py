import sys,io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')

def check(path, label, keywords):
    c = open(path, encoding='utf-8').read()
    all_ok = True
    for name, kw in keywords.items():
        ok = kw in c
        if not ok:
            print(f'  FAIL [{label}] {name}')
            all_ok = False
    return all_ok

# Generic checks for both versions
generic = {
    'G01 文件层级': '本协议正文及附件',
    'G02 最严标准': '最严格的标准执行',
    'G03 四要素': '不含税预估金额',
    'G04 预期利润': '不得就差额部分要求甲方赔偿',
    'G06 运输灵活': '乙方自行确定',
    'G07 整改上限': '整改超过2次',
    'G08 紧急采购': '紧急采购替代设备',
    'G09 隐蔽兜底': '隐蔽缺陷检验期届满后',
    'G10 保密限缩': '明确标记为',
    'G11 扣款明确': '第8.4(12)条',
    'G13 累积规则': '违约金累积规则',
    'G15 安全协议': '附件七',
    'G16 反商业贿赂': '反商业贿赂',
    'M3 统一管理': '统一协调管理',
    'M19 整改累计': '累计整改时间不超过60',
    'GONE 甲方违约': '甲方违约',  # Should be absent
}

print('=== 制式版 ===')
base = r'D:\5AI-Workspace\合同管理库\03_合同模板\②设备采购合同\制式版\②设备采购合同（制式版）.md'
c = open(base, encoding='utf-8').read()
ok = True
for name, kw in generic.items():
    if name == 'GONE 甲方违约':
        # This should NOT be present
        if '（1）**甲方违约**' in c:
            print(f'  FAIL 甲方违约未删除')
            ok = False
        else:
            pass  # silent pass
    else:
        if kw not in c:
            print(f'  FAIL {name}')
            ok = False
print(f'制式版: {"PASS" if ok else "PARTIAL"}')

print('\n=== 示例版 ===')
demo = r'D:\5AI-Workspace\合同管理库\03_合同模板\②设备采购合同\示例版\②设备采购合同（示例版）.md'
c2 = open(demo, encoding='utf-8').read()
ok2 = True
for name, kw in generic.items():
    if name == 'GONE 甲方违约':
        if '（1）**甲方违约**' in c2:
            print(f'  FAIL 甲方违约未删除')
            ok2 = False
    else:
        if kw not in c2:
            print(f'  FAIL {name}')
            ok2 = False
print(f'示例版: {"PASS" if ok2 else "PARTIAL"}')
print(f'\n全部通过: {ok and ok2}')
