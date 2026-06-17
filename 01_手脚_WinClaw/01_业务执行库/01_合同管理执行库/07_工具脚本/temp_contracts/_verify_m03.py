import io,sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')

oks = 0
fails = 0

# Check 制式版
p1 = r'D:\5AI-Workspace\合同管理库\03_合同模板\③设备维修合同\制式版\③设备维修合同（制式版）.md'
c1 = open(p1, encoding='utf-8').read()

# Check 示例版
p2 = r'D:\5AI-Workspace\合同管理库\03_合同模板\③设备维修合同\示例版\③设备维修合同（示例版）.md'
c2 = open(p2, encoding='utf-8').read()

checks_s = {
    'G01 文件层级': '效力高的',
    'G02 最严标准': '最严格的标准执行',
    'G04 预期利润': '预期利润损失',
    'G08 紧急第三方': '紧急委托第三方',
    'G10 保密限缩': '明确标记为',
    'G11 响应时限': '第7.4条约定的响应时限',
    'G13 累积规则': '违约金累积规则',
    'G15 安全协议': '统一协调管理',
    'G16 反商业贿赂': '30%',
    'G17 保证金补足': '保证金补足',
}
checks_d = {
    'G17 保证金': '保证金补足',
    'G16 反商业': '30%',
    'G15 安全': '统一协调管理',
    'G13 累积': '违约金累积规则',
}

print("=== 制式版 ===")
for name, kw in checks_s.items():
    ok = kw in c1
    if not ok:
        print(f"  FAIL: {name}")
        fails += 1
    else:
        oks += 1

# 甲方违约不应该存在
if "甲方未按合同约定时间支付款项" in c1:
    print("  FAIL: 甲方违约未删除")
    fails += 1
else:
    oks += 1

# 编号更新
if "第9.3条" in c1:
    oks += 1
else:
    print("  FAIL: 9.3编号未更新")
    fails += 1

print(f"\n=== 示例版 ===")
for name, kw in checks_d.items():
    ok = kw in c2
    if not ok:
        print(f"  FAIL: {name}")
        fails += 1
    else:
        oks += 1

# 示例版不应有甲方逾期付款
if "逾期付款违约金率" in c2:
    print("  FAIL: 示例版仍有逾期付款违约金")
    fails += 1
else:
    oks += 1

print(f"\n{'ALL PASS' if fails == 0 else 'FAILS: ' + str(fails)} (oks={oks})")
