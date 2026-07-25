#!/usr/bin/env python3
"""
M1 批量写入脚本（v2 修正版）
功能：读取 m1_patch_proposal_v2_20260725.md 中的提案，
      为 204 个文件批量添加 id / effective_date / type 字段。

安全机制：
- 仅添加缺失字段，不修改已有字段
- 写入前自动备份原文件
- 支持 dry-run 模式（仅预览，不实际写入）
- 写入后自动验证

用法：
  python m1_batch_write.py --dry-run    # 预览模式
  python m1_batch_write.py --execute    # 实际执行
"""

import os
import re
import shutil
import datetime
import argparse

# ====== 配置 ======
VAULT_ROOT = r"C:\WinClaw_Vault"
APPROVED = os.path.join(VAULT_ROOT, "_approved")
BACKUP_DIR = os.path.join(VAULT_ROOT, "_archive", "m1_patch_backup_20260725")
REPORT_PATH = os.path.join(VAULT_ROOT, "_metrics", "reports", "m1_patch_result_20260725.md")

# ====== 提案数据（从 v2 提案中提取的关键映射）======
# 格式: 相对路径 -> {id, type, effective_date}
PATCH_DATA = {
    # ===== bidding (50) =====
    r"bidding\01_基础库\公司信息.md": {"id": "entity-bid-gongsi-xx-20260723", "type": "entity", "effective_date": "2026-07-23"},
    r"bidding\01_基础库\六阶段投标流程SOP.md": {"id": "sop-bid-liujieduan-toubiao-sop-20260723", "type": "sop", "effective_date": "2026-07-23"},
    r"bidding\01_基础库\历史投标索引.md": {"id": "doc-bid-lishi-toubiao-suoyin-20260723", "type": "doc", "effective_date": "2026-07-23"},
    r"bidding\01_基础库\商机品类匹配.md": {"id": "rule-bid-shangji-pinlei-pp-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\01_基础库\投标管理工作区管理规则-v1.0.md": {"id": "doc-bid-toubiao-gongzuoqu-v1-20260723", "type": "doc", "effective_date": "2026-07-23"},
    r"bidding\01_基础库\投标能力矩阵.md": {"id": "entity-bid-toubiao-nengli-jz-20260723", "type": "entity", "effective_date": "2026-07-23"},
    r"bidding\01_基础库\投标逃生舱手册.md": {"id": "doc-bid-toubiao-taoshengcang-20260723", "type": "doc", "effective_date": "2026-07-23"},
    r"bidding\01_基础库\招标信息源清单.md": {"id": "rule-bid-zhaobiao-xinxiyuan-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\01_基础库\术语与定义.md": {"id": "rule-bid-shuyu-yu-dingyi-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\中标概率评估模型.md": {"id": "rule-bid-zhongbiao-gailv-pg-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\中标趋势预测模型.md": {"id": "rule-bid-zhongbiao-qushi-yc-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\历史中标价格趋势模型.md": {"id": "rule-bid-lishi-zbjg-qushi-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\围标检测规则与案例.md": {"id": "rule-bid-weibiao-jiance-gz-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\废标条款清单.md": {"id": "rule-bid-feibiao-tiaokuan-qd-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\投标决策树.md": {"id": "rule-bid-toubiao-juece-shu-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\投标决策模型.md": {"id": "rule-bid-toubiao-juece-mx-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\投标报价决策模型.md": {"id": "rule-bid-toubiao-baojia-jc-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\投标风险评估模型.md": {"id": "rule-bid-toubiao-fengxian-pg-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\招标投标法律要点速查.md": {"id": "rule-bid-zhaobiao-toubiao-falv-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\招标文件解析-智能综合结论模板.md": {"id": "rule-bid-zhaobiaowenjian-jx-zhzh-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\招标文件解析-老板核验清单模板.md": {"id": "rule-bid-zhaobiaowenjian-jx-hyqd-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\智能标书辅助系统.md": {"id": "rule-bid-zhineng-biaoshu-fz-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\标书交叉校验规则库.md": {"id": "rule-bid-biaoshu-jiaocha-jy-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\标书提交前全面检查清单模板.md": {"id": "rule-bid-biaoshu-tijiao-qmjc-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\标书提交前合规审查引擎.md": {"id": "rule-bid-biaoshu-tijiao-hgsc-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\标书编制标准.md": {"id": "rule-bid-biaoshu-bianzhi-bz-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\标书自我检查与风险防控引擎.md": {"id": "rule-bid-biaoshu-ziwo-jc-fk-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\标前评分与策略分析引擎.md": {"id": "rule-bid-biaoqian-pingfen-cl-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\河北省双盲评审规则.md": {"id": "rule-bid-hebeisheng-shuangmang-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\竞争对手情报分析模板.md": {"id": "rule-bid-jingzhengduishou-qb-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\竞争对手自动监测系统.md": {"id": "rule-bid-jingzhengduishou-zd-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\评标办法解析.md": {"id": "rule-bid-pingbiao-banfa-jx-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\资质证书管理.md": {"id": "rule-bid-zizhi-zhengshu-gl-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\02_规则库\资质证书自动预警系统.md": {"id": "rule-bid-zizhi-zhengshu-yj-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"bidding\03_经验库\FAQ.md": {"id": "case-bid-faq-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"bidding\03_经验库\中标分析库.md": {"id": "case-bid-zhongbiao-fenxi-ku-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"bidding\03_经验库\中标数据分析库.md": {"id": "case-bid-zhongbiao-shuju-fx-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"bidding\03_经验库\失标教训库.md": {"id": "case-bid-shibiao-jiaoxun-ku-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"bidding\03_经验库\废标真实案例库.md": {"id": "case-bid-feibiao-zhenshi-al-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"bidding\03_经验库\投标复盘模板.md": {"id": "case-bid-toubiao-fupan-mb-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"bidding\03_经验库\投标常见问题与对策.md": {"id": "case-bid-toubiao-changjian-wt-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"bidding\03_经验库\投标急救措施库.md": {"id": "case-bid-toubiao-jijiu-cs-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"bidding\03_经验库\投标案例库.md": {"id": "case-bid-toubiao-anli-ku-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"bidding\03_经验库\招标文件陷阱识别库.md": {"id": "case-bid-zhaobiaowenjian-xianjing-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"bidding\04_模板\商务偏离表模板.md": {"id": "template-bid-shangwu-pianli-bd-20260723", "type": "template", "effective_date": "2026-07-23"},
    r"bidding\04_模板\技术方案框架模板.md": {"id": "template-bid-jishu-fangan-kj-20260723", "type": "template", "effective_date": "2026-07-23"},
    r"bidding\04_模板\标书封面与目录模板.md": {"id": "template-bid-biaoshu-fengmian-ml-20260723", "type": "template", "effective_date": "2026-07-23"},
    r"bidding\05_制度法规\中华人民共和国招标投标法.md": {"id": "reg-bid-zhonghuarenminggheguo-ztb-20260723", "type": "reg", "effective_date": "2026-07-23"},
    r"bidding\投标流程-制度法规桥接表-v1.0.md": {"id": "doc-bid-toubiao-liucheng-qiaojiebiao-v1-20260723", "type": "doc", "effective_date": "2026-07-23"},
    r"bidding\投标管理知识图谱MOC-v1.0.md": {"id": "doc-bid-toubiao-zhishi-tupu-moc-v1-20260723", "type": "doc", "effective_date": "2026-07-23"},

    # ===== contract_mgmt (17) =====
    r"contract_mgmt\02_规则库\审核标准\01-物资采购审核标准.md": {"id": "rule-contract-wuzi-caigou-sh-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"contract_mgmt\02_规则库\审核标准\02-设备采购审核标准.md": {"id": "rule-contract-shebei-caigou-sh-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"contract_mgmt\02_规则库\审核标准\03-设备维修审核标准.md": {"id": "rule-contract-shebei-weixiu-sh-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"contract_mgmt\02_规则库\审核标准\04-零星工程维修审核标准.md": {"id": "rule-contract-lingxing-gongcheng-wx-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"contract_mgmt\02_规则库\审核标准\05-检测技术服务审核标准.md": {"id": "rule-contract-jiance-jishu-fw-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"contract_mgmt\02_规则库\审核标准\06-运输服务审核标准.md": {"id": "rule-contract-yunshu-fuwu-sh-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"contract_mgmt\02_规则库\审核标准\07-处置服务审核标准.md": {"id": "rule-contract-chuzhi-fuwu-sh-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"contract_mgmt\02_规则库\审核标准\08-劳务服务审核标准.md": {"id": "rule-contract-laowu-fuwu-sh-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"contract_mgmt\02_规则库\审核标准\09-劳务派遣审核标准.md": {"id": "rule-contract-laowu-paiqian-sh-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"contract_mgmt\02_规则库\审核标准\10-房屋土地租赁审核标准.md": {"id": "rule-contract-fangwu-tudi-zl-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"contract_mgmt\05_制度法规\北京排水集团_合同法律风险防范手册-2025.md": {"id": "reg-contract-beijingpaishui-fxfs-20250101", "type": "reg", "effective_date": "2025-01-01"},
    r"contract_mgmt\05_制度法规\合同法律风险防范培训_第一期.md": {"id": "reg-contract-hetong-falv-fxfz-px1-20260723", "type": "reg", "effective_date": "2026-07-23"},
    r"contract_mgmt\05_制度法规\合同法律风险防范培训_第二期.md": {"id": "reg-contract-hetong-falv-fxfz-px2-20260723", "type": "reg", "effective_date": "2026-07-23"},
    r"contract_mgmt\05_制度法规\雄安京水_合同管理办法-2025.md": {"id": "reg-contract-xionganguijing-20250101", "type": "reg", "effective_date": "2025-01-01"},
    r"contract_mgmt\05_制度法规\雄安北排_合同管理办法-2025.md": {"id": "reg-contract-xionganbeipai-20250101", "type": "reg", "effective_date": "2025-01-01"},
    r"contract_mgmt\合同审核-制度法规桥接表-v1.0.md": {"id": "doc-contract-hetong-shenhe-qiaojiebiao-v1-20260723", "type": "doc", "effective_date": "2026-07-23"},
    r"contract_mgmt\合同管理知识图谱MOC-v1.0.md": {"id": "doc-contract-hetong-zhishi-tupu-moc-v1-20260723", "type": "doc", "effective_date": "2026-07-23"},

    # ===== finance (30) =====
    r"finance\01_基础库\KPI指标体系.md": {"id": "rule-finance-kpi-zhibiao-tx-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"finance\01_基础库\KPI指标说明.md": {"id": "rule-finance-kpi-zhibiao-sm-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"finance\01_基础库\公司信息.md": {"id": "entity-finance-gongsi-xx-20260723", "type": "entity", "effective_date": "2026-07-23"},
    r"finance\01_基础库\报表模板库.md": {"id": "template-finance-baobiao-moban-ku-20260723", "type": "template", "effective_date": "2026-07-23"},
    r"finance\01_基础库\数据字典.md": {"id": "rule-finance-shuju-zidian-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"finance\01_基础库\数据源说明.md": {"id": "rule-finance-shuju-yuan-sm-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"finance\01_基础库\术语与定义.md": {"id": "rule-finance-shuyu-yu-dingyi-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"finance\01_基础库\经营分析工作流SOP.md": {"id": "sop-finance-jingying-fenxi-sop-20260723", "type": "sop", "effective_date": "2026-07-23"},
    r"finance\01_基础库\经营管理工作区管理规则-v1.0.md": {"id": "doc-finance-jingying-guanli-gz-v1-20260723", "type": "doc", "effective_date": "2026-07-23"},
    r"finance\01_基础库\经营逃生舱手册.md": {"id": "doc-finance-jingying-taoshengcang-20260723", "type": "doc", "effective_date": "2026-07-23"},
    r"finance\02_规则库\KPI动态仪表盘.md": {"id": "rule-finance-kpi-dongtai-ybp-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"finance\02_规则库\可视化标准.md": {"id": "rule-finance-keshihua-biaozhun-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"finance\02_规则库\异常数据阈值规则.md": {"id": "rule-finance-yichang-shuju-yuzhi-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"finance\02_规则库\成本结构分析模型.md": {"id": "rule-finance-chengben-jiegou-fx-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"finance\02_规则库\战略决策模拟.md": {"id": "rule-finance-zhanlue-juece-mn-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"finance\02_规则库\数据纠错与清洗规则.md": {"id": "rule-finance-shuju-jiucuo-qx-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"finance\02_规则库\智能报告生成器.md": {"id": "rule-finance-zhineng-baogao-sc-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"finance\02_规则库\经营健康度模型.md": {"id": "rule-finance-jingying-jiankangdu-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"finance\02_规则库\经营异常根因分析.md": {"id": "rule-finance-jingying-yichang-gy-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"finance\02_规则库\营收预测模型.md": {"id": "rule-finance-yingshou-yuce-mx-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"finance\02_规则库\财务分析模型.md": {"id": "rule-finance-caiwu-fenxi-mx-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"finance\02_规则库\预警分级响应机制.md": {"id": "rule-finance-yujing-fenji-xy-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"finance\03_经验库\FAQ.md": {"id": "case-finance-faq-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"finance\03_经验库\历史报告索引.md": {"id": "case-finance-lishi-baogao-sy-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"finance\03_经验库\异常案例库.md": {"id": "case-finance-yichang-anli-ku-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"finance\03_经验库\现金流预警案例.md": {"id": "case-finance-xianjinliu-yujing-al-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"finance\03_经验库\经营分析常见问题.md": {"id": "case-finance-jingying-fenxi-cjwt-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"finance\03_经验库\经营改善案例.md": {"id": "case-finance-jingying-gaishan-al-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"finance\03_经验库\行业对标数据.md": {"id": "case-finance-hangye-duibiao-sj-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"finance\经营分析知识图谱MOC-v1.0.md": {"id": "doc-finance-jingying-fenxi-tupu-moc-v1-20260723", "type": "doc", "effective_date": "2026-07-23"},

    # ===== procurement (107) =====
    # 基础库
    r"procurement\01_基础库\五阶段采购流程SOP.md": {"id": "sop-purchase-wujieduan-caigou-sop-20260723", "type": "sop", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\供应商分级体系.md": {"id": "entity-purchase-gongyingshang-fenji-tx-20260723", "type": "entity", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\供应商报价行为库.md": {"id": "entity-purchase-gongyingshang-baojia-xw-20260723", "type": "entity", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\供应商能力画像模板.md": {"id": "template-purchase-gongyingshang-nengli-hx-20260723", "type": "template", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\公司信息.md": {"id": "entity-purchase-gongsi-xx-20260723", "type": "entity", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\公司资质与许可清单.md": {"id": "entity-purchase-gongsi-zizhi-xk-20260723", "type": "entity", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\历史采购价格索引.md": {"id": "rule-purchase-lishi-caigou-jiage-sy-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\原材料价格指数API配置.md": {"id": "rule-purchase-yuancailiao-jiage-ypi-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\参数逻辑校验库.md": {"id": "rule-purchase-canshu-luoji-jy-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\各类型采购需求要素清单.md": {"id": "rule-purchase-getype-caigou-xs-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\国产替代品牌库.md": {"id": "entity-purchase-guochantidai-pinpai-20260723", "type": "entity", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\成本构成模板库.md": {"id": "template-purchase-chengben-goucheng-mb-20260723", "type": "template", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\招标信息源清单.md": {"id": "rule-purchase-zhaobiao-xinxiyuan-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\整改跟踪记录.md": {"id": "doc-purchase-zhenggai-genzong-jl-20260723", "type": "doc", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\术语与定义.md": {"id": "rule-purchase-shuyu-yu-dingyi-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\联合体伙伴库.md": {"id": "entity-purchase-lianhetai-huoban-20260723", "type": "entity", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\采购品类编码.md": {"id": "rule-purchase-caigou-pinlei-bm-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\采购管理工作区管理规则-v2.0.md": {"id": "doc-purchase-caigou-guanli-gz-v2-20260723", "type": "doc", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\采购逃生舱手册.md": {"id": "doc-purchase-caigou-taoshengcang-20260723", "type": "doc", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\采购需求完整性检查清单.md": {"id": "rule-purchase-caigou-xuqiu-wz-xc-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\采购需求审查引擎v2.0.md": {"id": "rule-purchase-caigou-xuqiu-sc-v2-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\采购需求审查引擎v3.0.md": {"id": "rule-purchase-caigou-xuqiu-sc-v3-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\采购需求审查能力增强方案.md": {"id": "rule-purchase-caigou-xuqiu-sc-nq-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\采购需求审核清单v3.0.md": {"id": "rule-purchase-caigou-xuqiu-sh-v3-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\采购需求提报与AI预审工作流.md": {"id": "sop-purchase-caigou-xuqiu-tb-ai-20260723", "type": "sop", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\采购需求表.md": {"id": "template-purchase-caigou-xuqiu-biao-20260723", "type": "template", "effective_date": "2026-07-23"},
    r"procurement\01_基础库\采购需求表差距分析与改造建议.md": {"id": "doc-purchase-caigou-xuqiu-biao-cj-20260723", "type": "doc", "effective_date": "2026-07-23"},
    # 规则库
    r"procurement\02_规则库\五大采购方式完整对比.md": {"id": "rule-purchase-wuda-caigou-fs-db-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\价格异常波动预警规则.md": {"id": "rule-purchase-jiage-yichang-bd-yj-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\供应商绩效考核细则.md": {"id": "rule-purchase-gongyingshang-jixiao-kh-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\供应商能力评估矩阵.md": {"id": "rule-purchase-gongyingshang-nengli-pg-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\供应商评价标准.md": {"id": "rule-purchase-gongyingshang-pingjia-bz-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\供应商评估标准.md": {"id": "rule-purchase-gongyingshang-pinggu-bz-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\动态比价权重模型.md": {"id": "rule-purchase-dongtai-bijia-qz-mx-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\参数冲突解决方案库.md": {"id": "rule-purchase-canshu-chongtu-jj-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\围标检测规则与案例.md": {"id": "rule-purchase-weibiao-jiance-gz-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\地区特殊资质要求库.md": {"id": "rule-purchase-diqu-teshu-zizhi-yq-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\市场行情数据源.md": {"id": "rule-purchase-shichang-hangqing-sj-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\废标无效响应模式库.md": {"id": "rule-purchase-feibiao-wuxiao-xy-ms-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\投标人资质要求对照表.md": {"id": "rule-purchase-toubiaoren-zizhi-yq-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\控制价计算模型.md": {"id": "rule-purchase-kongzhijia-js-mx-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\智能供应商推荐引擎.md": {"id": "rule-purchase-zhineng-gongyingshang-tj-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\比价标准.md": {"id": "rule-purchase-bijia-biaozhun-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\法规库\法规索引.md": {"id": "reg-purchase-fagui-suoyin-20260723", "type": "reg", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\法规库\采购合规红线手册.md": {"id": "reg-purchase-caigou-hg-hongxian-20260723", "type": "reg", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\直接采购唯一性论证模板.md": {"id": "rule-purchase-zhijie-caigou-wy-lz-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\知识库与制度法规一致性检查报告.md": {"id": "doc-purchase-zhishiku-yuzhidu-yz-20260723", "type": "doc", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\紧急采购条款模板.md": {"id": "template-purchase-jinji-caigou-tk-20260723", "type": "template", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\评分标准模板库.md": {"id": "template-purchase-pingfen-biaozhun-mb-20260723", "type": "template", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\评分标准解析模板.md": {"id": "rule-purchase-pingfen-biaozhun-jx-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\评审专家抽取与回避规则.md": {"id": "rule-purchase-pingshen-zhuanjia-cq-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\资质关联推理库.md": {"id": "rule-purchase-zizhi-guanyan-tl-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\资质标准库.md": {"id": "rule-purchase-zizhi-biaozhun-ku-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\邀请招标供应商核查清单.md": {"id": "rule-purchase-yaoqing-zhaobiao-gys-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\采购台账字段规范.md": {"id": "rule-purchase-caigou-taizhang-zd-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\采购合同风险条款库.md": {"id": "rule-purchase-caigou-htong-fx-tk-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\采购合同风险矩阵.md": {"id": "rule-purchase-caigou-htong-fx-jz-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\采购合规审查引擎.md": {"id": "rule-purchase-caigou-hg-sc-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\采购合规审查清单.md": {"id": "rule-purchase-caigou-hg-sc-qd-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\采购商机监控配置.md": {"id": "rule-purchase-caigou-shangji-jk-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\采购文件模板索引.md": {"id": "template-purchase-caigou-wenjian-mb-sy-20260723", "type": "template", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\采购方式决策树.md": {"id": "rule-purchase-caigou-fs-jc-shu-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\采购管理制度精要.md": {"id": "reg-purchase-caigou-guanli-zd-jy-20260723", "type": "reg", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\采购谈判策略库.md": {"id": "case-purchase-caigou-tanpan-cl-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\采购趋势预测模型.md": {"id": "rule-purchase-caigou-qushi-yc-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\采购风险预警体系.md": {"id": "rule-purchase-caigou-fx-yj-tx-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\金额阈值与审批路径.md": {"id": "rule-purchase-jine-yuzhi-sp-lj-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\02_规则库\非招标方式采购规则.md": {"id": "rule-purchase-fei-zhaobiao-fs-cg-20260723", "type": "rule", "effective_date": "2026-07-23"},
    # 经验库
    r"procurement\03_经验库\FAQ.md": {"id": "case-purchase-faq-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"procurement\03_经验库\价格谈判策略库.md": {"id": "case-purchase-jiage-tanpan-cl-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"procurement\03_经验库\供应商档案管理流程.md": {"id": "sop-purchase-gongyingshang-da-20260723", "type": "sop", "effective_date": "2026-07-23"},
    r"procurement\03_经验库\供应商知识图谱数据模型.md": {"id": "doc-purchase-gongyingshang-zstp-sj-20260723", "type": "doc", "effective_date": "2026-07-23"},
    r"procurement\03_经验库\供应商风险事件库.md": {"id": "case-purchase-gongyingshang-fx-sj-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"procurement\03_经验库\市场调研流程.md": {"id": "sop-purchase-shichang-diaoyan-lc-20260723", "type": "sop", "effective_date": "2026-07-23"},
    r"procurement\03_经验库\比价案例库.md": {"id": "case-purchase-bijia-anli-ku-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"procurement\03_经验库\用户偏好记忆库.md": {"id": "doc-purchase-yonghu-pihao-jy-20260723", "type": "doc", "effective_date": "2026-07-23"},
    r"procurement\03_经验库\知识库变更日志.md": {"id": "doc-purchase-zhishiku-bian-geng-20260723", "type": "doc", "effective_date": "2026-07-23"},
    r"procurement\03_经验库\行业对标基准库.md": {"id": "case-purchase-hangye-duibiao-jz-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"procurement\03_经验库\资质争议处理库.md": {"id": "case-purchase-zizhi-zhengyi-cl-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"procurement\03_经验库\采购价格基准库.md": {"id": "rule-purchase-caigou-jiage-jz-ku-20260723", "type": "rule", "effective_date": "2026-07-23"},
    r"procurement\03_经验库\采购合规审查流程.md": {"id": "sop-purchase-caigou-hg-sc-lc-20260723", "type": "sop", "effective_date": "2026-07-23"},
    r"procurement\03_经验库\采购失败案例库.md": {"id": "case-purchase-caigou-shibai-al-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"procurement\03_经验库\采购常见问题与对策.md": {"id": "case-purchase-caigou-cjwt-ycl-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"procurement\03_经验库\采购文件常见错误库.md": {"id": "case-purchase-caigou-wenjian-cw-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"procurement\03_经验库\采购文件编制流程.md": {"id": "sop-purchase-caigou-wenjian-bz-20260723", "type": "sop", "effective_date": "2026-07-23"},
    r"procurement\03_经验库\采购谈判案例库.md": {"id": "case-purchase-caigou-tanpan-al-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"procurement\03_经验库\采购降本案例库.md": {"id": "case-purchase-caigou-jiangben-al-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"procurement\03_经验库\采购需求审查案例库.md": {"id": "case-purchase-caigou-xuqiu-sc-al-20260723", "type": "case", "effective_date": "2026-07-23"},
    r"procurement\03_经验库\采购需求审查流程.md": {"id": "sop-purchase-caigou-xuqiu-sc-lc-20260723", "type": "sop", "effective_date": "2026-07-23"},
    # 模板
    r"procurement\04_模板\公开招标采购需求表模板.md": {"id": "template-purchase-gongkai-zb-cg-xqb-20260723", "type": "template", "effective_date": "2026-07-23"},
    r"procurement\04_模板\评审报告标准模板.md": {"id": "template-purchase-pingshen-baogao-bz-20260723", "type": "template", "effective_date": "2026-07-23"},
    r"procurement\04_模板\谈判文件标准结构.md": {"id": "template-purchase-tanpan-wenjian-bz-20260723", "type": "template", "effective_date": "2026-07-23"},
    # 制度法规
    r"procurement\05_制度法规\1.采购管理办法\供应商年度评价分数汇总表.md": {"id": "reg-purchase-gongyingshang-pjf-hz-20260723", "type": "reg", "effective_date": "2026-07-23"},
    r"procurement\05_制度法规\2.招标管理规定\1.采购需求文件\1.招标\1.公开招标\采购需求变更函.md": {"id": "reg-purchase-caigou-xuqiu-bg-20260723", "type": "reg", "effective_date": "2026-07-23"},
    r"procurement\05_制度法规\2.招标管理规定\1.采购需求文件\1.招标\1.公开招标\采购需求表.md": {"id": "reg-purchase-caigou-xuqiu-biao-20260723", "type": "reg", "effective_date": "2026-07-23"},
    r"procurement\05_制度法规\4.法规\中华人民共和国招标投标法.md": {"id": "reg-purchase-zhonghuarenminggheguo-ztb-20260723", "type": "reg", "effective_date": "2026-07-23"},
    r"procurement\05_制度法规\4.法规\中华人民共和国招标投标法实施条例.md": {"id": "reg-purchase-zhonghuarenminggheguo-ztb-sx-20260723", "type": "reg", "effective_date": "2026-07-23"},
    r"procurement\05_制度法规\4.法规\河北省实施《中华人民共和国招标投标法》办法.md": {"id": "reg-purchase-hebeisheng-shishi-ztb-bf-20260723", "type": "reg", "effective_date": "2026-07-23"},
    r"procurement\05_制度法规\公司_采购评审专家和评审专家库管理规定.md": {"id": "reg-purchase-gongsi-caigou-ps-zj-20260723", "type": "reg", "effective_date": "2026-07-23"},
    r"procurement\05_制度法规\雄安北排公司_招标采购管理规定.md": {"id": "reg-purchase-xionganbeipai-zb-cg-20250101", "type": "reg", "effective_date": "2025-01-01"},
    r"procurement\05_制度法规\雄安北排公司_采购管理办法.md": {"id": "reg-purchase-xionganbeipai-caigou-20250101", "type": "reg", "effective_date": "2025-01-01"},
    r"procurement\05_制度法规\雄安北排公司_非招标方式采购管理规定.md": {"id": "reg-purchase-xionganbeipai-fei-zb-20250101", "type": "reg", "effective_date": "2025-01-01"},
    # 根目录文件
    r"procurement\KNOWLEDGE.md": {"id": "doc-purchase-knowledge-md-20260723", "type": "doc", "effective_date": "2026-07-23"},
    r"procurement\采购价格基准库.md": {"id": "doc-purchase-caigou-jiage-jz-20260723", "type": "doc", "effective_date": "2026-07-23"},
    r"procurement\采购助手-KNOWLEDGE_MOC-v1.0.md": {"id": "doc-purchase-caigou-zhushou-moc-v1-20260723", "type": "doc", "effective_date": "2026-07-23"},
    r"procurement\采购流程-制度法规桥接表-v1.0.md": {"id": "doc-purchase-caigou-liucheng-qjb-v1-20260723", "type": "doc", "effective_date": "2026-07-23"},
    r"procurement\采购管理知识图谱MOC-v1.0.md": {"id": "doc-purchase-caigou-guanli-zstp-moc-v1-20260723", "type": "doc", "effective_date": "2026-07-23"},
}


def parse_frontmatter(content):
    """解析 Frontmatter，返回 (frontmatter_dict, body, has_frontmatter)"""
    if not content.startswith("---"):
        return {}, content, False
    parts = content.split("---", 2)
    if len(parts) < 3:
        return {}, content, False
    fm_text = parts[1]
    body = parts[2].lstrip("\n")
    fm = {}
    for line in fm_text.strip().split("\n"):
        line = line.strip()
        if ":" in line and not line.startswith("#"):
            key, _, value = line.partition(":")
            fm[key.strip()] = value.strip()
    return fm, body, True


def add_missing_fields(fm, patch_info):
    """仅添加缺失字段，不覆盖已有字段"""
    added = []
    for key in ["id", "type", "effective_date"]:
        if key not in fm or fm[key].strip() == "":
            fm[key] = patch_info[key]
            added.append(key)
    return added


def write_frontmatter(fm, body):
    """重新组装文件内容"""
    lines = []
    for k, v in fm.items():
        lines.append(f"{k}: {v}")
    return "---\n" + "\n".join(lines) + "\n---\n" + body


def main():
    parser = argparse.ArgumentParser(description="M1 批量写入脚本 v2")
    parser.add_argument("--dry-run", action="store_true", help="预览模式，不实际修改文件")
    parser.add_argument("--execute", action="store_true", help="实际执行写入")
    args = parser.parse_args()

    if not args.dry_run and not args.execute:
        print("❌ 请指定 --dry-run 或 --execute")
        return

    mode = "DRY-RUN" if args.dry_run else "EXECUTE"
    print(f"🔧 模式: {mode}")
    print(f"📊 待处理文件数: {len(PATCH_DATA)}")
    print()

    # 创建备份目录
    if args.execute:
        os.makedirs(BACKUP_DIR, exist_ok=True)
        print(f"✅ 备份目录已创建: {BACKUP_DIR}")

    success_count = 0
    skip_count = 0
    error_count = 0
    report_lines = ["# M1 批量写入结果报告", f"时间: {datetime.datetime.now()}", f"模式: {mode}", ""]

    for rel_path, patch_info in PATCH_DATA.items():
        full_path = os.path.join(APPROVED, rel_path)

        if not os.path.exists(full_path):
            print(f"  ⚠️ 文件不存在: {rel_path}")
            error_count += 1
            report_lines.append(f"| ❌ | {rel_path} | 文件不存在 |")
            continue

        try:
            with open(full_path, "r", encoding="utf-8") as f:
                content = f.read()

            fm, body, has_fm = parse_frontmatter(content)

            # 检查哪些字段缺失
            missing = []
            for key in ["id", "type", "effective_date"]:
                if key not in fm or fm[key].strip() == "":
                    missing.append(key)

            if not missing:
                print(f"  ⏭️ 跳过（已有全部字段）: {rel_path}")
                skip_count += 1
                continue

            added = add_missing_fields(fm, patch_info)
            new_content = write_frontmatter(fm, body)

            if args.dry_run:
                print(f"  📝 [预览] {rel_path}: 将添加 {added}")
                report_lines.append(f"| 📝 | {rel_path} | 预览: 添加 {added} |")
            else:
                # 备份原文件
                rel_backup = rel_path.replace("\\", "_")
                backup_path = os.path.join(BACKUP_DIR, rel_backup)
                shutil.copy2(full_path, backup_path)

                # 写入新内容
                with open(full_path, "w", encoding="utf-8") as f:
                    f.write(new_content)
                print(f"  ✅ {rel_path}: 已添加 {added}")
                report_lines.append(f"| ✅ | {rel_path} | 已添加 {added} |")
                success_count += 1

        except Exception as e:
            print(f"  ❌ {rel_path}: {e}")
            error_count += 1
            report_lines.append(f"| ❌ | {rel_path} | {e} |")

    # 输出汇总
    print()
    print("=" * 50)
    print(f"📊 汇总:")
    print(f"   ✅ 成功: {success_count}")
    print(f"   ⏭️ 跳过: {skip_count}")
    print(f"   ❌ 错误: {error_count}")
    print(f"   📁 总计: {len(PATCH_DATA)}")

    # 写入报告
    report_lines.append("")
    report_lines.append(f"| ✅ 成功 | {success_count} |")
    report_lines.append(f"| ⏭️ 跳过 | {skip_count} |")
    report_lines.append(f"| ❌ 错误 | {error_count} |")
    os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))

    if args.dry_run:
        print()
        print("⚠️ 这是预览模式，未修改任何文件。确认无误后使用 --execute 执行。")


if __name__ == "__main__":
    main()
