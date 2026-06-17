import sys,io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')

path = r'D:\5AI-Workspace\合同管理库\03_合同模板\①物资采购合同\示例版\①物资采购合同（示例版）.md'
c = open(path, encoding='utf-8').read()

checks = [
    ('M8 文件层级', '本协议正文及附件'),
    ('M10 最严标准', '最严格的标准执行'),
    ('M9 四要素', '不含税预估金额'),
    ('M7 预期利润', '不得就差额部分要求甲方赔偿'),
    ('M25 标题', '3.3 合同价格'),
    ('M11 20工作日', '20个工作日内'),
    ('M21 三档供货', '三档'),
    ('M23 运输灵活', '乙方自行确定'),
    ('M24 检验期分类', '简单物资'),
    ('M3 整改上限', '整改超过2次'),
    ('M18 隐蔽兜底', '隐蔽缺陷检验期届满后'),
    ('M4 紧急采购', '紧急采购替代标的物'),
    ('M15 误差容忍', '计量误差容忍'),
    ('M12 保密限缩', '明确标记为“保密”'),
    ('M22 售后分级', '售后服务等级'),
    ('M26 扣款明确', '第8.4(12)条'),
    ('M5 累积规则', '违约金累积规则'),
    ('M20 日费率', '0.5‰'),
    ('M6 5日解约', '超过5日的'),
    ('M13 验收起算', '自该批次标的物验收合格'),
    ('M16 暂停付款', '暂停支付后续'),
    ('M1 同步签署', '同步签署'),
    ('M2 反商业贿赂', '反商业贿赂'),
    ('M19 甲方核查', '甲方已核查'),
    ('M17 附件五', '附件五'),
]

all_ok = True
for label, keyword in checks:
    ok = keyword in c
    print(f'  {"PASS" if ok else "FAIL"} {label}')
    if not ok:
        all_ok = False
        print(f'        找不到: {keyword}')

# Check attachments
for fname, kw in [
    ('附件一-标的物清单（示例版）.md', '售后服务等级'),
    ('附件二-结算单（示例版）.md', '大写金额'),
    ('附件三-任务单（示例版）.md', '乙方确认栏'),
    ('附件四-验收单（示例版）.md', '不合格处理方式'),
]:
    full = r'D:\5AI-Workspace\合同管理库\03_合同模板\①物资采购合同\示例版\\' + fname
    content = open(full, encoding='utf-8').read()
    ok = kw in content
    print(f'  {"PASS" if ok else "FAIL"} [{fname}] {kw}')
    if not ok:
        all_ok = False

print(f'\n全部通过: {all_ok}')
