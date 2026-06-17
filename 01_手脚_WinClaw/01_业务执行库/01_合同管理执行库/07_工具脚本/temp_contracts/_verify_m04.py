import io,sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')

p1 = r'D:\5AI-Workspace\合同管理库\03_合同模板\④零星工程维修合同\制式版\④零星工程维修合同（制式版）.md'
c1 = open(p1, encoding='utf-8').read()

checks = {
    'G01 层级': '效力低的文件不得',
    'G10 保密': '明确标记为',
    'G12 删除': '10.1 甲方违约责任',  # SHOULD NOT EXIST
    'G13 累积': '违约金累积规则',
    'G15 安全模板': '03_合同模板/安全生产管理协议',
    'G16 反商业': '预估总价的30%',
    'G17 保证金': '保证金补足',
    'S3 付款20': '默认20个',  
    'S5 扣款': '结算款/质保金/履约保证金',
}

fails = 0
for name, kw in checks.items():
    if name == 'G12 删除':
        if kw in c1:
            print(f'  FAIL: {name} - still present')
            fails += 1
    elif kw not in c1:
        print(f'  FAIL: {name}')
        fails += 1

# Check 示例版
p2 = r'D:\5AI-Workspace\合同管理库\03_合同模板\④零星工程维修合同\示例版\④零星工程维修合同（示例版）.md'
c2 = open(p2, encoding='utf-8').read()
for kw in ['20个工作日', '结算款/质保金/履约保证金']:
    if kw not in c2:
        print(f'  FAIL 示例版: {kw}')
        fails += 1

print(f"\n{'ALL PASS' if fails == 0 else f'FAILS: {fails}'}")
