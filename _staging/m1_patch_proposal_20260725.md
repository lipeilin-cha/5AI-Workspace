# M1 字段补全提案

## 概要
- **生成日期**: 2026-07-25
- **待补全文件**: 204
- **文件总数**: 462

## 按业务域统计

| 业务域 | 待补全文件数 | 占比 |
|--------|------------|------|
| bidding | 50 | 24.5% |
| contract_mgmt | 17 | 8.3% |
| finance | 30 | 14.7% |
| procurement | 107 | 52.5% |

## 补全规则

### id 格式
`[type]-[domain]-[name]-[date]`

| 参数 | 来源 | 示例 |
|------|------|------|
| type | 子目录映射 | entity/rule/case/template/reg |
| domain | 一级目录映射 | contract/purchase/bid/finance |
| name | 文件名中文缩写（6位） | 根据实际文件名生成 |
| date | Windows 创建日期 | 20260723 |

### effective_date
Windows 文件创建日期，格式 YYYY-MM-DD

## 完整提案清单

### bidding (50 个文件)

| 文件路径 | 建议 ID | 生效日期 | 缺失字段 |
|----------|---------|----------|----------|
| bidding\01_基础库\公司信息.md | entity-bid-公司信息-20260723 | 2026-07-23 | id, effective_date |
| bidding\01_基础库\六阶段投标流程SOP.md | entity-bid-六阶段投标流-20260723 | 2026-07-23 | id, effective_date |
| bidding\01_基础库\历史投标索引.md | entity-bid-历史投标索引-20260723 | 2026-07-23 | id, effective_date |
| bidding\01_基础库\商机品类匹配.md | entity-bid-商机品类匹配-20260723 | 2026-07-23 | id, effective_date |
| bidding\01_基础库\投标管理工作区管理规则-v1.0.md | entity-bid-投标管理工作-20260723 | 2026-07-23 | id, effective_date |
| bidding\01_基础库\投标能力矩阵.md | entity-bid-投标能力矩阵-20260723 | 2026-07-23 | id, effective_date |
| bidding\01_基础库\投标逃生舱手册.md | entity-bid-投标逃生舱手-20260723 | 2026-07-23 | id, effective_date |
| bidding\01_基础库\招标信息源清单.md | entity-bid-招标信息源清-20260723 | 2026-07-23 | id, effective_date |
| bidding\01_基础库\术语与定义.md | entity-bid-术语与定义-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\中标概率评估模型.md | rule-bid-中标概率评估-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\中标趋势预测模型.md | rule-bid-中标趋势预测-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\历史中标价格趋势模型.md | rule-bid-历史中标价格-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\围标检测规则与案例.md | rule-bid-围标检测规则-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\废标条款清单.md | rule-bid-废标条款清单-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\投标决策树.md | rule-bid-投标决策树-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\投标决策模型.md | rule-bid-投标决策模型-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\投标报价决策模型.md | rule-bid-投标报价决策-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\投标风险评估模型.md | rule-bid-投标风险评估-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\招标投标法律要点速查.md | rule-bid-招标投标法律-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\招标文件解析-智能综合结论模板.md | rule-bid-招标文件解析-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\招标文件解析-老板核验清单模板.md | rule-bid-招标文件解析-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\智能标书辅助系统.md | rule-bid-智能标书辅助-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\标书交叉校验规则库.md | rule-bid-标书交叉校验-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\标书提交前全面检查清单模板.md | rule-bid-标书提交前全-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\标书提交前合规审查引擎.md | rule-bid-标书提交前合-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\标书编制标准.md | rule-bid-标书编制标准-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\标书自我检查与风险防控引擎.md | rule-bid-标书自我检查-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\标前评分与策略分析引擎.md | rule-bid-标前评分与策-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\河北省双盲评审规则.md | rule-bid-河北省双盲评-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\竞争对手情报分析模板.md | rule-bid-竞争对手情报-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\竞争对手自动监测系统.md | rule-bid-竞争对手自动-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\评标办法解析.md | rule-bid-评标办法解析-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\资质证书管理.md | rule-bid-资质证书管理-20260723 | 2026-07-23 | id, effective_date |
| bidding\02_规则库\资质证书自动预警系统.md | rule-bid-资质证书自动-20260723 | 2026-07-23 | id, effective_date |
| bidding\03_经验库\FAQ.md | case-bid-faq-20260723 | 2026-07-23 | id, effective_date |
| bidding\03_经验库\中标分析库.md | case-bid-中标分析库-20260723 | 2026-07-23 | id, effective_date |
| bidding\03_经验库\中标数据分析库.md | case-bid-中标数据分析-20260723 | 2026-07-23 | id, effective_date |
| bidding\03_经验库\失标教训库.md | case-bid-失标教训库-20260723 | 2026-07-23 | id, effective_date |
| bidding\03_经验库\废标真实案例库.md | case-bid-废标真实案例-20260723 | 2026-07-23 | id, effective_date |
| bidding\03_经验库\投标复盘模板.md | case-bid-投标复盘模板-20260723 | 2026-07-23 | id, effective_date |
| bidding\03_经验库\投标常见问题与对策.md | case-bid-投标常见问题-20260723 | 2026-07-23 | id, effective_date |
| bidding\03_经验库\投标急救措施库.md | case-bid-投标急救措施-20260723 | 2026-07-23 | id, effective_date |
| bidding\03_经验库\投标案例库.md | case-bid-投标案例库-20260723 | 2026-07-23 | id, effective_date |
| bidding\03_经验库\招标文件陷阱识别库.md | case-bid-招标文件陷阱-20260723 | 2026-07-23 | id, effective_date |
| bidding\04_模板\商务偏离表模板.md | template-bid-商务偏离表模-20260723 | 2026-07-23 | id, effective_date |
| bidding\04_模板\技术方案框架模板.md | template-bid-技术方案框架-20260723 | 2026-07-23 | id, effective_date |
| bidding\04_模板\标书封面与目录模板.md | template-bid-标书封面与目-20260723 | 2026-07-23 | id, effective_date |
| bidding\05_制度法规\中华人民共和国招标投标法.md | reg-bid-中华人民共和-20260723 | 2026-07-23 | id, effective_date |
| bidding\投标流程-制度法规桥接表-v1.0.md | doc-bid-投标流程制度-20260723 | 2026-07-23 | id, effective_date |
| bidding\投标管理知识图谱MOC-v1.0.md | doc-bid-投标管理知识-20260723 | 2026-07-23 | id, effective_date |

### contract_mgmt (17 个文件)

| 文件路径 | 建议 ID | 生效日期 | 缺失字段 |
|----------|---------|----------|----------|
| contract_mgmt\02_规则库\审核标准\01-物资采购审核标准.md | rule-contract-物资采购审核-20260723 | 2026-07-23 | id, effective_date |
| contract_mgmt\02_规则库\审核标准\02-设备采购审核标准.md | rule-contract-设备采购审核-20260723 | 2026-07-23 | id, effective_date |
| contract_mgmt\02_规则库\审核标准\03-设备维修审核标准.md | rule-contract-设备维修审核-20260723 | 2026-07-23 | id, effective_date |
| contract_mgmt\02_规则库\审核标准\04-零星工程维修审核标准.md | rule-contract-零星工程维修-20260723 | 2026-07-23 | id, effective_date |
| contract_mgmt\02_规则库\审核标准\05-检测技术服务审核标准.md | rule-contract-检测技术服务-20260723 | 2026-07-23 | id, effective_date |
| contract_mgmt\02_规则库\审核标准\06-运输服务审核标准.md | rule-contract-运输服务审核-20260723 | 2026-07-23 | id, effective_date |
| contract_mgmt\02_规则库\审核标准\07-处置服务审核标准.md | rule-contract-处置服务审核-20260723 | 2026-07-23 | id, effective_date |
| contract_mgmt\02_规则库\审核标准\08-劳务服务审核标准.md | rule-contract-劳务服务审核-20260723 | 2026-07-23 | id, effective_date |
| contract_mgmt\02_规则库\审核标准\09-劳务派遣审核标准.md | rule-contract-劳务派遣审核-20260723 | 2026-07-23 | id, effective_date |
| contract_mgmt\02_规则库\审核标准\10-房屋土地租赁审核标准.md | rule-contract-房屋土地租赁-20260723 | 2026-07-23 | id, effective_date |
| contract_mgmt\05_制度法规\北京排水集团_合同法律风险防范手册-2025.md | reg-contract-北京排水集团-20260723 | 2026-07-23 | id, effective_date |
| contract_mgmt\05_制度法规\合同法律风险防范培训_第一期.md | reg-contract-合同法律风险-20260723 | 2026-07-23 | id, effective_date |
| contract_mgmt\05_制度法规\合同法律风险防范培训_第二期.md | reg-contract-合同法律风险-20260723 | 2026-07-23 | id, effective_date |
| contract_mgmt\05_制度法规\雄安京水_合同管理办法-2025.md | reg-contract-雄安京水合同-20260723 | 2026-07-23 | id, effective_date |
| contract_mgmt\05_制度法规\雄安北排_合同管理办法-2025.md | reg-contract-雄安北排合同-20260723 | 2026-07-23 | id, effective_date |
| contract_mgmt\合同审核-制度法规桥接表-v1.0.md | doc-contract-合同审核制度-20260723 | 2026-07-23 | id, effective_date |
| contract_mgmt\合同管理知识图谱MOC-v1.0.md | doc-contract-合同管理知识-20260723 | 2026-07-23 | id, effective_date |

### finance (30 个文件)

| 文件路径 | 建议 ID | 生效日期 | 缺失字段 |
|----------|---------|----------|----------|
| finance\01_基础库\KPI指标体系.md | entity-finance-kpi指标体-20260723 | 2026-07-23 | id, effective_date |
| finance\01_基础库\KPI指标说明.md | entity-finance-kpi指标说-20260723 | 2026-07-23 | id, effective_date |
| finance\01_基础库\公司信息.md | entity-finance-公司信息-20260723 | 2026-07-23 | id, effective_date |
| finance\01_基础库\报表模板库.md | entity-finance-报表模板库-20260723 | 2026-07-23 | id, effective_date |
| finance\01_基础库\数据字典.md | entity-finance-数据字典-20260723 | 2026-07-23 | id, effective_date |
| finance\01_基础库\数据源说明.md | entity-finance-数据源说明-20260723 | 2026-07-23 | id, effective_date |
| finance\01_基础库\术语与定义.md | entity-finance-术语与定义-20260723 | 2026-07-23 | id, effective_date |
| finance\01_基础库\经营分析工作流SOP.md | entity-finance-经营分析工作-20260723 | 2026-07-23 | id, effective_date |
| finance\01_基础库\经营管理工作区管理规则-v1.0.md | entity-finance-经营管理工作-20260723 | 2026-07-23 | id, effective_date |
| finance\01_基础库\经营逃生舱手册.md | entity-finance-经营逃生舱手-20260723 | 2026-07-23 | id, effective_date |
| finance\02_规则库\KPI动态仪表盘.md | rule-finance-kpi动态仪-20260723 | 2026-07-23 | id, effective_date |
| finance\02_规则库\可视化标准.md | rule-finance-可视化标准-20260723 | 2026-07-23 | id, effective_date |
| finance\02_规则库\异常数据阈值规则.md | rule-finance-异常数据阈值-20260723 | 2026-07-23 | id, effective_date |
| finance\02_规则库\成本结构分析模型.md | rule-finance-成本结构分析-20260723 | 2026-07-23 | id, effective_date |
| finance\02_规则库\战略决策模拟.md | rule-finance-战略决策模拟-20260723 | 2026-07-23 | id, effective_date |
| finance\02_规则库\数据纠错与清洗规则.md | rule-finance-数据纠错与清-20260723 | 2026-07-23 | id, effective_date |
| finance\02_规则库\智能报告生成器.md | rule-finance-智能报告生成-20260723 | 2026-07-23 | id, effective_date |
| finance\02_规则库\经营健康度模型.md | rule-finance-经营健康度模-20260723 | 2026-07-23 | id, effective_date |
| finance\02_规则库\经营异常根因分析.md | rule-finance-经营异常根因-20260723 | 2026-07-23 | id, effective_date |
| finance\02_规则库\营收预测模型.md | rule-finance-营收预测模型-20260723 | 2026-07-23 | id, effective_date |
| finance\02_规则库\财务分析模型.md | rule-finance-财务分析模型-20260723 | 2026-07-23 | id, effective_date |
| finance\02_规则库\预警分级响应机制.md | rule-finance-预警分级响应-20260723 | 2026-07-23 | id, effective_date |
| finance\03_经验库\FAQ.md | case-finance-faq-20260723 | 2026-07-23 | id, effective_date |
| finance\03_经验库\历史报告索引.md | case-finance-历史报告索引-20260723 | 2026-07-23 | id, effective_date |
| finance\03_经验库\异常案例库.md | case-finance-异常案例库-20260723 | 2026-07-23 | id, effective_date |
| finance\03_经验库\现金流预警案例.md | case-finance-现金流预警案-20260723 | 2026-07-23 | id, effective_date |
| finance\03_经验库\经营分析常见问题.md | case-finance-经营分析常见-20260723 | 2026-07-23 | id, effective_date |
| finance\03_经验库\经营改善案例.md | case-finance-经营改善案例-20260723 | 2026-07-23 | id, effective_date |
| finance\03_经验库\行业对标数据.md | case-finance-行业对标数据-20260723 | 2026-07-23 | id, effective_date |
| finance\经营分析知识图谱MOC-v1.0.md | doc-finance-经营分析知识-20260723 | 2026-07-23 | id, effective_date |

### procurement (107 个文件)

| 文件路径 | 建议 ID | 生效日期 | 缺失字段 |
|----------|---------|----------|----------|
| procurement\01_基础库\五阶段采购流程SOP.md | entity-purchase-五阶段采购流-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\供应商分级体系.md | entity-purchase-供应商分级体-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\供应商报价行为库.md | entity-purchase-供应商报价行-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\供应商能力画像模板.md | entity-purchase-供应商能力画-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\公司信息.md | entity-purchase-公司信息-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\公司资质与许可清单.md | entity-purchase-公司资质与许-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\历史采购价格索引.md | entity-purchase-历史采购价格-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\原材料价格指数API配置.md | entity-purchase-原材料价格指-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\参数逻辑校验库.md | entity-purchase-参数逻辑校验-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\各类型采购需求要素清单.md | entity-purchase-各类型采购需-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\国产替代品牌库.md | entity-purchase-国产替代品牌-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\成本构成模板库.md | entity-purchase-成本构成模板-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\招标信息源清单.md | entity-purchase-招标信息源清-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\整改跟踪记录.md | entity-purchase-整改跟踪记录-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\术语与定义.md | entity-purchase-术语与定义-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\联合体伙伴库.md | entity-purchase-联合体伙伴库-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\采购品类编码.md | entity-purchase-采购品类编码-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\采购管理工作区管理规则-v2.0.md | entity-purchase-采购管理工作-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\采购逃生舱手册.md | entity-purchase-采购逃生舱手-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\采购需求完整性检查清单.md | entity-purchase-采购需求完整-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\采购需求审查引擎v2.0.md | entity-purchase-采购需求审查-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\采购需求审查引擎v3.0.md | entity-purchase-采购需求审查-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\采购需求审查能力增强方案.md | entity-purchase-采购需求审查-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\采购需求审核清单v3.0.md | entity-purchase-采购需求审核-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\采购需求提报与AI预审工作流.md | entity-purchase-采购需求提报-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\采购需求表.md | entity-purchase-采购需求表-20260723 | 2026-07-23 | id, effective_date |
| procurement\01_基础库\采购需求表差距分析与改造建议.md | entity-purchase-采购需求表差-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\五大采购方式完整对比.md | rule-purchase-五大采购方式-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\价格异常波动预警规则.md | rule-purchase-价格异常波动-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\供应商绩效考核细则.md | rule-purchase-供应商绩效考-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\供应商能力评估矩阵.md | rule-purchase-供应商能力评-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\供应商评价标准.md | rule-purchase-供应商评价标-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\供应商评估标准.md | rule-purchase-供应商评估标-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\动态比价权重模型.md | rule-purchase-动态比价权重-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\参数冲突解决方案库.md | rule-purchase-参数冲突解决-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\围标检测规则与案例.md | rule-purchase-围标检测规则-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\地区特殊资质要求库.md | rule-purchase-地区特殊资质-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\市场行情数据源.md | rule-purchase-市场行情数据-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\废标无效响应模式库.md | rule-purchase-废标无效响应-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\投标人资质要求对照表.md | rule-purchase-投标人资质要-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\控制价计算模型.md | rule-purchase-控制价计算模-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\智能供应商推荐引擎.md | rule-purchase-智能供应商推-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\比价标准.md | rule-purchase-比价标准-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\法规库\法规索引.md | rule-purchase-法规索引-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\法规库\采购合规红线手册.md | rule-purchase-采购合规红线-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\直接采购唯一性论证模板.md | rule-purchase-直接采购唯一-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\知识库与制度法规一致性检查报告.md | rule-purchase-知识库与制度-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\紧急采购条款模板.md | rule-purchase-紧急采购条款-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\评分标准模板库.md | rule-purchase-评分标准模板-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\评分标准解析模板.md | rule-purchase-评分标准解析-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\评审专家抽取与回避规则.md | rule-purchase-评审专家抽取-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\资质关联推理库.md | rule-purchase-资质关联推理-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\资质标准库.md | rule-purchase-资质标准库-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\邀请招标供应商核查清单.md | rule-purchase-邀请招标供应-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购台账字段规范.md | rule-purchase-采购台账字段-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购合同风险条款库.md | rule-purchase-采购合同风险-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购合同风险矩阵.md | rule-purchase-采购合同风险-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购合规审查引擎.md | rule-purchase-采购合规审查-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购合规审查清单.md | rule-purchase-采购合规审查-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购商机监控配置.md | rule-purchase-采购商机监控-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购文件模板索引.md | rule-purchase-采购文件模板-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购方式决策树.md | rule-purchase-采购方式决策-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购管理制度精要.md | rule-purchase-采购管理制度-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购谈判策略库.md | rule-purchase-采购谈判策略-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购趋势预测模型.md | rule-purchase-采购趋势预测-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购风险预警体系.md | rule-purchase-采购风险预警-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\金额阈值与审批路径.md | rule-purchase-金额阈值与审-20260723 | 2026-07-23 | id, effective_date |
| procurement\02_规则库\非招标方式采购规则.md | rule-purchase-非招标方式采-20260723 | 2026-07-23 | id, effective_date |
| procurement\03_经验库\FAQ.md | case-purchase-faq-20260723 | 2026-07-23 | id, effective_date |
| procurement\03_经验库\价格谈判策略库.md | case-purchase-价格谈判策略-20260723 | 2026-07-23 | id, effective_date |
| procurement\03_经验库\供应商档案管理流程.md | case-purchase-供应商档案管-20260723 | 2026-07-23 | id, effective_date |
| procurement\03_经验库\供应商知识图谱数据模型.md | case-purchase-供应商知识图-20260723 | 2026-07-23 | id, effective_date |
| procurement\03_经验库\供应商风险事件库.md | case-purchase-供应商风险事-20260723 | 2026-07-23 | id, effective_date |
| procurement\03_经验库\市场调研流程.md | case-purchase-市场调研流程-20260723 | 2026-07-23 | id, effective_date |
| procurement\03_经验库\比价案例库.md | case-purchase-比价案例库-20260723 | 2026-07-23 | id, effective_date |
| procurement\03_经验库\用户偏好记忆库.md | case-purchase-用户偏好记忆-20260723 | 2026-07-23 | id, effective_date |
| procurement\03_经验库\知识库变更日志.md | case-purchase-知识库变更日-20260723 | 2026-07-23 | id, effective_date |
| procurement\03_经验库\行业对标基准库.md | case-purchase-行业对标基准-20260723 | 2026-07-23 | id, effective_date |
| procurement\03_经验库\资质争议处理库.md | case-purchase-资质争议处理-20260723 | 2026-07-23 | id, effective_date |
| procurement\03_经验库\采购价格基准库.md | case-purchase-采购价格基准-20260723 | 2026-07-23 | id, effective_date |
| procurement\03_经验库\采购合规审查流程.md | case-purchase-采购合规审查-20260723 | 2026-07-23 | id, effective_date |
| procurement\03_经验库\采购失败案例库.md | case-purchase-采购失败案例-20260723 | 2026-07-23 | id, effective_date |
| procurement\03_经验库\采购常见问题与对策.md | case-purchase-采购常见问题-20260723 | 2026-07-23 | id, effective_date |
| procurement\03_经验库\采购文件常见错误库.md | case-purchase-采购文件常见-20260723 | 2026-07-23 | id, effective_date |
| procurement\03_经验库\采购文件编制流程.md | case-purchase-采购文件编制-20260723 | 2026-07-23 | id, effective_date |
| procurement\03_经验库\采购谈判案例库.md | case-purchase-采购谈判案例-20260723 | 2026-07-23 | id, effective_date |
| procurement\03_经验库\采购降本案例库.md | case-purchase-采购降本案例-20260723 | 2026-07-23 | id, effective_date |
| procurement\03_经验库\采购需求审查案例库.md | case-purchase-采购需求审查-20260723 | 2026-07-23 | id, effective_date |
| procurement\03_经验库\采购需求审查流程.md | case-purchase-采购需求审查-20260723 | 2026-07-23 | id, effective_date |
| procurement\04_模板\公开招标采购需求表模板.md | template-purchase-公开招标采购-20260723 | 2026-07-23 | id, effective_date |
| procurement\04_模板\评审报告标准模板.md | template-purchase-评审报告标准-20260723 | 2026-07-23 | id, effective_date |
| procurement\04_模板\谈判文件标准结构.md | template-purchase-谈判文件标准-20260723 | 2026-07-23 | id, effective_date |
| procurement\05_制度法规\1.采购管理办法\供应商年度评价分数汇总表.md | reg-purchase-供应商年度评-20260723 | 2026-07-23 | id, effective_date |
| procurement\05_制度法规\2.招标管理规定\1.采购需求文件\1.招标\1.公开招标\采购需求变更函.md | reg-purchase-采购需求变更-20260723 | 2026-07-23 | id, effective_date |
| procurement\05_制度法规\2.招标管理规定\1.采购需求文件\1.招标\1.公开招标\采购需求表.md | reg-purchase-采购需求表-20260723 | 2026-07-23 | id, effective_date |
| procurement\05_制度法规\4.法规\中华人民共和国招标投标法.md | reg-purchase-中华人民共和-20260723 | 2026-07-23 | id, effective_date |
| procurement\05_制度法规\4.法规\中华人民共和国招标投标法实施条例.md | reg-purchase-中华人民共和-20260723 | 2026-07-23 | id, effective_date |
| procurement\05_制度法规\4.法规\河北省实施《中华人民共和国招标投标法》办法.md | reg-purchase-河北省实施中-20260723 | 2026-07-23 | id, effective_date |
| procurement\05_制度法规\公司_采购评审专家和评审专家库管理规定.md | reg-purchase-公司采购评审-20260723 | 2026-07-23 | id, effective_date |
| procurement\05_制度法规\雄安北排公司_招标采购管理规定.md | reg-purchase-雄安北排公司-20260723 | 2026-07-23 | id, effective_date |
| procurement\05_制度法规\雄安北排公司_采购管理办法.md | reg-purchase-雄安北排公司-20260723 | 2026-07-23 | id, effective_date |
| procurement\05_制度法规\雄安北排公司_非招标方式采购管理规定.md | reg-purchase-雄安北排公司-20260723 | 2026-07-23 | id, effective_date |
| procurement\KNOWLEDGE.md | doc-purchase-knowle-20260723 | 2026-07-23 | id, effective_date |
| procurement\采购价格基准库.md | doc-purchase-采购价格基准-20260723 | 2026-07-23 | id, effective_date |
| procurement\采购助手-KNOWLEDGE_MOC-v1.0.md | doc-purchase-采购助手kn-20260723 | 2026-07-23 | id, effective_date |
| procurement\采购流程-制度法规桥接表-v1.0.md | doc-purchase-采购流程制度-20260723 | 2026-07-23 | id, effective_date |
| procurement\采购管理知识图谱MOC-v1.0.md | doc-purchase-采购管理知识-20260723 | 2026-07-23 | id, effective_date |

## 说明

1. 本提案为只读输出，未修改任何原文件
2. 请老板审阅后批示：批准/修改/拒绝
3. 批准后由 AI 执行批量写入
