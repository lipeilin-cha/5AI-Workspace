import sys,io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')

path = r'D:\5AI-Workspace\合同管理库\03_合同模板\①物资采购合同\制式版\①物资采购合同（制式版）.md'
c = open(path, encoding='utf-8').read()
print(f'正文: {len(c)}字')

checks = [
    ('M8 文件层级', '本协议正文及附件'),
    ('M10 最严标准', '最严格的标准执行'),
    ('M9 四要素', '不含税预估金额'),
    ('M7 预期利润', '不得就差额部分要求甲方赔偿'),
    ('M11 20工作日', '20个工作日内'),
    ('M21 三档供货', '三档'),
    ('M23 运输灵活', '乙方自行确定'),
    ('M24 检验期分类', '简单物资'),
    ('M3 整改上限', '整改超过2次'),
    ('M18 隐蔽兜底', '隐蔽缺陷检验期届满后'),
    ('M4 紧急采购', '紧急采购替代标的物'),
    ('M5 累积规则', '违约金累积规则'),
    ('M20 日费率', '0.5'),
    ('M6 5日解约', '超过5日的'),
    ('M12 保密限缩', '明确标记为'),
    ('M13 验收起算', '自该批次标的物验收合格'),
    ('M16 暂停付款', '暂停支付后续'),
    ('M1 同步签署', '同步签署'),
    ('M2 反商业贿赂', '反商业贿赂'),
    ('M22 售后分级', '售后服务等级'),
]

all_ok = True
for label, keyword in checks:
    ok = keyword in c
    print(f'  {"PASS" if ok else "FAIL"} {label}: {keyword}')
    if not ok:
        all_ok = False

# Check attachments too
for fname, checks2 in [
    ('附件一-标的物清单（制式版）.md', [('M22A 售后列', '售后服务等级'), ('M28 关键运行', '关键运行物资')]),
    ('附件二-结算单（制式版）.md', [('M27 大写金额', '大写金额')]),
    ('附件三-任务单（制式版）.md', [('M14 乙方确认', '乙方确认栏')]),
    ('附件四-验收单（制式版）.md', [('D6 不合格处理', '退货')]),
]:
    full = r'D:\5AI-Workspace\合同管理库\03_合同模板\①物资采购合同\制式版\\' + fname
    content = open(full, encoding='utf-8').read()
    for label, kw in checks2:
        ok = kw in content
        print(f'  {"PASS" if ok else "FAIL"} [{fname}] {label}: {kw}')
        if not ok:
            all_ok = False

print(f'\n全部通过: {all_ok}')
