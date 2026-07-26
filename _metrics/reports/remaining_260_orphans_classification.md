# 260 孤岛分类报告

> 生成时间: 2026-07-26 12:06
> 数据源: `wiki/maps/knowledge_topology.graphml` (v1.5 Phase 4.2)

## 一、总览

| 分类 | 数量 | 占比 | 处置策略 |
|:---|:---:|:---:|:---|
| 🏝️ Anchor（天然锚点） | 32 | 12% | 标记 node_type，不强制连接 |
| 🔗 Structural（应连未连） | 228 | 88% | 定向补链 |
| 🧟 Zombie（僵尸文件） | 0 | 0% | 归档至 _archive/zombies_20260726/ |
| **合计** | **260** | **100%** | |

## 二、按域分布

| 域 | 孤岛数 | Anchor | Structural | Zombie | 重点补链方向 |
|:---|:---:|:---:|:---:|:---:|:---|
| bidding | 41 | 3 | 38 | 0 | 流程↔资质↔评标 |
| contract_mgmt | 103 | 9 | 94 | 0 | 合同模板↔审核标准 |
| finance | 28 | 6 | 22 | 0 | 模型↔KPI↔报表 |
| procurement | 88 | 14 | 74 | 0 | 规则↔模板↔案例 |

## 三、Top 5 优先补链（高业务价值）

| # | 文件 | 域 | 大小 | 建议连接方向 |
|:---:|:---|:---:|:---:|:---|
| 1 | `contract_mgmt\02_规则库\审核标准\致命红线清单.md` | contract_mgmt | 50KB | 同domain核心节点 |
| 2 | `contract_mgmt\02_规则库\法规库\核心法规要点.md` | contract_mgmt | 46KB | 同domain核心节点 |
| 3 | `contract_mgmt\03_合同模板\④零星工程维修合同\制式版\④零星工程维修合同（制式版）.md` | contract_mgmt | 38KB | 同domain核心节点 |
| 4 | `bidding\02_规则库\标书自我检查与风险防控引擎.md` | bidding | 28KB | 同domain核心节点 |
| 5 | `contract_mgmt\03_合同模板\制式合同编制工作手册.md` | contract_mgmt | 23KB | 同domain核心节点 |

## 四、定向补链建议清单（Top 30）

| # | 文件 | 域 | 大小 | 建议 |
|:---:|:---|:---:|:---:|:---|
| 1 | `contract_mgmt\02_规则库\审核标准\致命红线清单.md` | contract_mgmt | 50KB | → 合同审核标准·核心规则库 |
| 2 | `contract_mgmt\02_规则库\法规库\核心法规要点.md` | contract_mgmt | 46KB | → 合同审核标准·核心规则库 |
| 3 | `contract_mgmt\03_合同模板\④零星工程维修合同\制式版\④零星工程维修合同（制式版）.md` | contract_mgmt | 38KB | → 合同审核标准·核心规则库 |
| 4 | `bidding\02_规则库\标书自我检查与风险防控引擎.md` | bidding | 28KB | → 投标流程SOP·废标条款清单 |
| 5 | `contract_mgmt\03_合同模板\制式合同编制工作手册.md` | contract_mgmt | 23KB | → 合同审核标准·核心规则库 |
| 6 | `procurement\05_制度法规\雄安北排公司_采购管理办法.md` | procurement | 23KB | → 采购管理知识图谱MOC |
| 7 | `procurement\03_经验库\采购价格基准库.md` | procurement | 21KB | → 采购价格基准库·供应商分级 |
| 8 | `contract_mgmt\03_合同模板\⑦处置服务合同\示例版\⑦处置服务合同（示例版）.md` | contract_mgmt | 21KB | → 合同审核标准·核心规则库 |
| 9 | `procurement\05_制度法规\公司_采购评审专家和评审专家库管理规定.md` | procurement | 20KB | → 采购管理知识图谱MOC |
| 10 | `contract_mgmt\03_合同模板\⑧劳务服务合同\制式版\⑧劳务服务合同（制式版）.md` | contract_mgmt | 19KB | → 合同审核标准·核心规则库 |
| 11 | `finance\01_基础库\报表模板库.md` | finance | 18KB | → KPI指标体系 |
| 12 | `contract_mgmt\03_合同模板\⑧劳务服务合同\示例版\⑧劳务服务合同（示例版）.md` | contract_mgmt | 18KB | → 合同审核标准·核心规则库 |
| 13 | `procurement\02_规则库\投标人资质要求对照表.md` | procurement | 17KB | → 采购管理知识图谱MOC |
| 14 | `contract_mgmt\03_合同模板\⑥运输服务合同\示例版\⑥运输服务合同（示例版）.md` | contract_mgmt | 16KB | → 合同审核标准·核心规则库 |
| 15 | `procurement\02_规则库\采购合同风险矩阵.md` | procurement | 15KB | → 采购管理办法·采购规则库 |
| 16 | `finance\02_规则库\数据纠错与清洗规则.md` | finance | 14KB | → KPI指标体系 |
| 17 | `procurement\01_基础库\采购需求审查引擎v3.0.md` | procurement | 14KB | → 采购需求审批标准·采购流程SOP |
| 18 | `procurement\03_经验库\价格谈判策略库.md` | procurement | 13KB | → 采购管理知识图谱MOC |
| 19 | `contract_mgmt\03_合同模板\⑯综合采购框架合同\示例版\⑯综合采购框架合同（示例版）.md` | contract_mgmt | 13KB | → 合同审核标准·核心规则库 |
| 20 | `contract_mgmt\03_合同模板\①物资采购合同\制式版\合同使用说明.md` | contract_mgmt | 12KB | → 合同审核标准·核心规则库 |
| 21 | `finance\02_规则库\成本结构分析模型.md` | finance | 12KB | → KPI指标体系 |
| 22 | `procurement\03_经验库\采购降本案例库.md` | procurement | 12KB | → 采购管理知识图谱MOC |
| 23 | `finance\02_规则库\营收预测模型.md` | finance | 11KB | → KPI指标体系 |
| 24 | `bidding\03_经验库\失标教训库.md` | bidding | 11KB | → 投标流程SOP·废标条款清单 |
| 25 | `bidding\03_经验库\中标数据分析库.md` | bidding | 11KB | → 投标流程SOP·废标条款清单 |
| 26 | `contract_mgmt\03_合同模板\⑮专业服务合同\制式版\合同使用说明.md` | contract_mgmt | 10KB | → 合同审核标准·核心规则库 |
| 27 | `bidding\02_规则库\投标风险评估模型.md` | bidding | 9KB | → 投标流程SOP·废标条款清单 |
| 28 | `procurement\01_基础库\采购需求审查引擎v2.0.md` | procurement | 9KB | → 采购需求审批标准·采购流程SOP |
| 29 | `bidding\02_规则库\废标条款清单.md` | bidding | 9KB | → 投标流程SOP·废标条款清单 |
| 30 | `procurement\采购流程-制度法规桥接表-v1.0.md` | procurement | 8KB | → 采购管理知识图谱MOC |

## 五、Zombie 归档清单

（无）

## 六、完整孤岛清单

### Anchor（32 个）

- `contract_mgmt\KNOWLEDGE.md` (4744B, contract_mgmt)
- `contract_mgmt\合同管理知识图谱MOC-v1.0.md` (4556B, contract_mgmt)
- `finance\经营分析知识图谱MOC-v1.0.md` (2151B, finance)
- `procurement\KNOWLEDGE.md` (4005B, procurement)
- `procurement\采购助手-KNOWLEDGE_MOC-v1.0.md` (3570B, procurement)
- `bidding\01_基础库\历史投标索引.md` (3840B, bidding)
- `bidding\01_基础库\术语与定义.md` (1254B, bidding)
- `bidding\03_经验库\废标真实案例库.md` (1222B, bidding)
- `contract_mgmt\01_基础库\合同台账字段定义.md` (2799B, contract_mgmt)
- `contract_mgmt\01_基础库\术语与定义.md` (2558B, contract_mgmt)
- `contract_mgmt\03_经验库\FAQ.md` (3469B, contract_mgmt)
- `contract_mgmt\03_经验库\常见漏洞与对策.md` (4982B, contract_mgmt)
- `contract_mgmt\04_模板\C03_常见合同风险条款库.md` (3176B, contract_mgmt)
- `contract_mgmt\04_模板\合同素材库_README.md` (1241B, contract_mgmt)
- `contract_mgmt\02_规则库\法规库\法规索引.md` (3174B, contract_mgmt)
- `finance\01_基础库\KPI指标体系.md` (2035B, finance)
- `finance\01_基础库\数据字典.md` (2132B, finance)
- `finance\01_基础库\术语与定义.md` (1043B, finance)
- `finance\02_规则库\预警分级响应机制.md` (2220B, finance)
- `finance\03_经验库\历史报告索引.md` (669B, finance)
- `procurement\01_基础库\供应商分级体系.md` (1731B, procurement)
- `procurement\01_基础库\历史采购价格索引.md` (1326B, procurement)
- `procurement\01_基础库\术语与定义.md` (1220B, procurement)
- `procurement\01_基础库\采购需求完整性检查清单.md` (2527B, procurement)
- `procurement\02_规则库\价格异常波动预警规则.md` (2359B, procurement)
- `procurement\02_规则库\市场行情数据源.md` (3622B, procurement)
- `procurement\02_规则库\资质标准库.md` (2411B, procurement)
- `procurement\03_经验库\供应商知识图谱数据模型.md` (904B, procurement)
- `procurement\03_经验库\市场调研流程.md` (4166B, procurement)
- `procurement\03_经验库\采购文件编制流程.md` (4133B, procurement)
- `procurement\03_经验库\采购需求审查流程.md` (4010B, procurement)
- `procurement\02_规则库\法规库\法规索引.md` (4279B, procurement)

### Structural（228 个）

- `contract_mgmt\合同审核-制度法规桥接表-v1.0.md` (7637B, contract_mgmt)
- `procurement\采购流程-制度法规桥接表-v1.0.md` (9161B, procurement)
- `procurement\采购管理知识图谱MOC-v1.0.md` (5274B, procurement)
- `bidding\01_基础库\六阶段投标流程SOP.md` (2230B, bidding)
- `bidding\01_基础库\商机品类匹配.md` (7262B, bidding)
- `bidding\01_基础库\投标管理工作区管理规则-v1.0.md` (8149B, bidding)
- `bidding\01_基础库\投标能力矩阵.md` (2025B, bidding)
- `bidding\01_基础库\资质证书_标准清单.md` (2140B, bidding)
- `bidding\01_基础库\资质证书库.md` (813B, bidding)
- `bidding\02_规则库\中标概率评估模型.md` (1696B, bidding)
- `bidding\02_规则库\中标趋势预测模型.md` (1282B, bidding)
- `bidding\02_规则库\历史中标价格趋势模型.md` (4160B, bidding)
- `bidding\02_规则库\废标条款清单.md` (9405B, bidding)
- `bidding\02_规则库\投标决策树.md` (1460B, bidding)
- `bidding\02_规则库\投标决策模型.md` (2544B, bidding)
- `bidding\02_规则库\投标报价决策模型.md` (7725B, bidding)
- `bidding\02_规则库\投标风险评估模型.md` (9815B, bidding)
- `bidding\02_规则库\招标投标法律要点速查.md` (4782B, bidding)
- `bidding\02_规则库\招标文件解析-智能综合结论模板.md` (3155B, bidding)
- `bidding\02_规则库\招标文件解析-老板核验清单模板.md` (3089B, bidding)
- `bidding\02_规则库\智能标书辅助系统.md` (1276B, bidding)
- `bidding\02_规则库\标书交叉校验规则库.md` (3901B, bidding)
- `bidding\02_规则库\标书提交前全面检查清单模板.md` (5042B, bidding)
- `bidding\02_规则库\标书提交前合规审查引擎.md` (5825B, bidding)
- `bidding\02_规则库\标书编制标准.md` (1827B, bidding)
- `bidding\02_规则库\标书自我检查与风险防控引擎.md` (28749B, bidding)
- `bidding\02_规则库\标前评分与策略分析引擎.md` (6302B, bidding)
- `bidding\02_规则库\河北省双盲评审规则.md` (4024B, bidding)
- `bidding\02_规则库\竞争对手情报分析模板.md` (2016B, bidding)
- `bidding\02_规则库\竞争对手自动监测系统.md` (1183B, bidding)
- `bidding\02_规则库\评标办法解析.md` (2185B, bidding)
- `bidding\03_经验库\中标分析库.md` (1095B, bidding)
- `bidding\03_经验库\中标数据分析库.md` (11587B, bidding)
- `bidding\03_经验库\失标教训库.md` (11856B, bidding)
- `bidding\03_经验库\投标复盘模板.md` (1926B, bidding)
- `bidding\03_经验库\投标常见问题与对策.md` (1768B, bidding)
- `bidding\03_经验库\投标急救措施库.md` (2618B, bidding)
- `bidding\03_经验库\招标文件陷阱识别库.md` (2006B, bidding)
- `bidding\04_模板\商务偏离表模板.md` (1231B, bidding)
- `bidding\04_模板\技术方案框架模板.md` (1591B, bidding)
- `bidding\04_模板\标书封面与目录模板.md` (1458B, bidding)
- `contract_mgmt\01_基础库\七阶段流程SOP.md` (3908B, contract_mgmt)
- `contract_mgmt\01_基础库\合同分类与模板映射.md` (3367B, contract_mgmt)
- `contract_mgmt\01_基础库\合同编码体系.md` (2034B, contract_mgmt)
- `contract_mgmt\02_规则库\合同风险评估模型.md` (3914B, contract_mgmt)
- `contract_mgmt\02_规则库\风险矩阵.md` (2975B, contract_mgmt)
- `contract_mgmt\03_合同模板\制式合同编制工作手册.md` (24356B, contract_mgmt)
- `contract_mgmt\03_经验库\供应商评级与知识图谱方案.md` (7274B, contract_mgmt)
- `contract_mgmt\03_经验库\历史合同特征分析.md` (4932B, contract_mgmt)
- `contract_mgmt\03_经验库\合同争议处理指南.md` (7009B, contract_mgmt)
- `contract_mgmt\03_经验库\合同变更管理指南.md` (6094B, contract_mgmt)
- `contract_mgmt\03_经验库\合同履行监控指南.md` (6466B, contract_mgmt)
- `contract_mgmt\03_经验库\合同谈判要点.md` (1123B, contract_mgmt)
- `contract_mgmt\03_经验库\审核案例库.md` (1015B, contract_mgmt)
- `contract_mgmt\03_经验库\审核清单更新流程.md` (2770B, contract_mgmt)
- `contract_mgmt\04_模板\C02_审核意见标准模板.md` (1208B, contract_mgmt)
- `contract_mgmt\04_模板\合同编制信息收集卡.md` (4542B, contract_mgmt)
- `contract_mgmt\05_制度法规\北京排水集团_合同法律风险防范手册-2025.md` (2950B, contract_mgmt)
- `contract_mgmt\02_规则库\审核标准\17-安全生产管理协议审核标准.md` (6975B, contract_mgmt)
- `contract_mgmt\02_规则库\审核标准\合同法律定性对照表.md` (2892B, contract_mgmt)
- `contract_mgmt\02_规则库\审核标准\审核要点总览.md` (5376B, contract_mgmt)
- `contract_mgmt\02_规则库\审核标准\致命红线清单.md` (51744B, contract_mgmt)
- `contract_mgmt\02_规则库\审核标准\附件完整性检查清单.md` (5788B, contract_mgmt)
- `contract_mgmt\02_规则库\法规库\公司内部管理办法.md` (3423B, contract_mgmt)
- `contract_mgmt\02_规则库\法规库\合同法律风险防范手册.md` (7205B, contract_mgmt)
- `contract_mgmt\02_规则库\法规库\核心法规要点.md` (47277B, contract_mgmt)
- `contract_mgmt\03_合同模板\安全生产管理协议\安全生产管理协议（通用版）使用说明.md` (3874B, contract_mgmt)
- `contract_mgmt\03_合同模板\①物资采购合同\制式版\合同使用说明.md` (12604B, contract_mgmt)
- `contract_mgmt\03_合同模板\②设备采购合同\制式版\合同使用说明.md` (8488B, contract_mgmt)
- `contract_mgmt\03_合同模板\②设备采购合同\制式版\附件一-设备清单及报价（制式版）.md` (1467B, contract_mgmt)
- `contract_mgmt\03_合同模板\②设备采购合同\示例版\附件一-设备清单及报价（示例版）.md` (1795B, contract_mgmt)
- `contract_mgmt\03_合同模板\③设备维修合同\制式版\合同使用说明.md` (6058B, contract_mgmt)
- `contract_mgmt\03_合同模板\③设备维修合同\制式版\附件一-维修设备清单（含备件报价）.md` (3231B, contract_mgmt)
- `contract_mgmt\03_合同模板\③设备维修合同\制式版\附件七-巡检计划表与故障响应矩阵.md` (7732B, contract_mgmt)
- `contract_mgmt\03_合同模板\③设备维修合同\制式版\附件三-维修进度计划.md` (2979B, contract_mgmt)
- `contract_mgmt\03_合同模板\③设备维修合同\制式版\附件二-维修范围与技术标准.md` (3905B, contract_mgmt)
- `contract_mgmt\03_合同模板\③设备维修合同\制式版\附件五-安全生产管理协议.md` (5231B, contract_mgmt)
- `contract_mgmt\03_合同模板\③设备维修合同\制式版\附件八-维修验收单.md` (3489B, contract_mgmt)
- `contract_mgmt\03_合同模板\③设备维修合同\制式版\附件四-验收标准.md` (4238B, contract_mgmt)
- `contract_mgmt\03_合同模板\③设备维修合同\示例版\附件一-维修设备清单（示例版）.md` (3924B, contract_mgmt)
- `contract_mgmt\03_合同模板\③设备维修合同\示例版\附件七-巡检计划表与故障响应矩阵（示例版）.md` (4514B, contract_mgmt)
- `contract_mgmt\03_合同模板\③设备维修合同\示例版\附件三-维修进度计划（示例版）.md` (2185B, contract_mgmt)
- `contract_mgmt\03_合同模板\③设备维修合同\示例版\附件五-安全生产管理协议（示例版）.md` (2328B, contract_mgmt)
- `contract_mgmt\03_合同模板\③设备维修合同\示例版\附件八-维修验收单（示例版）.md` (1343B, contract_mgmt)
- `contract_mgmt\03_合同模板\④零星工程维修合同\制式版\④零星工程维修合同（制式版）.md` (39436B, contract_mgmt)
- `contract_mgmt\03_合同模板\④零星工程维修合同\制式版\合同使用说明.md` (8074B, contract_mgmt)
- `contract_mgmt\03_合同模板\④零星工程维修合同\制式版\附件七-有限空间作业专项方案（制式版）.md` (7873B, contract_mgmt)
- `contract_mgmt\03_合同模板\④零星工程维修合同\制式版\附件三-安全文明施工协议（制式版）.md` (9079B, contract_mgmt)
- `contract_mgmt\03_合同模板\④零星工程维修合同\制式版\附件五-施工任务单（制式版）.md` (3820B, contract_mgmt)
- `contract_mgmt\03_合同模板\④零星工程维修合同\制式版\附件六-工程量确认单（制式版）.md` (4401B, contract_mgmt)
- `contract_mgmt\03_合同模板\④零星工程维修合同\制式版\附件四-工程质量保修书（制式版）.md` (4298B, contract_mgmt)
- `contract_mgmt\03_合同模板\④零星工程维修合同\示例版\④零星工程维修合同（示例版）.md` (4408B, contract_mgmt)
- `contract_mgmt\03_合同模板\④零星工程维修合同\示例版\附件七-有限空间作业专项方案（示例版）.md` (6381B, contract_mgmt)
- `contract_mgmt\03_合同模板\④零星工程维修合同\示例版\附件三-安全文明施工协议（示例版）.md` (2494B, contract_mgmt)
- `contract_mgmt\03_合同模板\④零星工程维修合同\示例版\附件五-施工任务单（示例版）.md` (4324B, contract_mgmt)
- `contract_mgmt\03_合同模板\④零星工程维修合同\示例版\附件六-工程量确认单（示例版）.md` (3755B, contract_mgmt)
- `contract_mgmt\03_合同模板\④零星工程维修合同\示例版\附件四-工程质量保修书（示例版）.md` (1564B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑤检测技术服务合同\制式版\合同使用说明.md` (8008B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑥运输服务合同\制式版\合同使用说明.md` (7267B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑥运输服务合同\制式版\附件三-运输交接单（制式版）.md` (1352B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑥运输服务合同\示例版\⑥运输服务合同（示例版）.md` (16496B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑥运输服务合同\示例版\附件一-运输范围与路线（示例版）.md` (1107B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑥运输服务合同\示例版\附件三-运输交接单（示例版）.md` (1078B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑥运输服务合同\示例版\附件二-运输单价及费用说明（示例版）.md` (1089B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑦处置服务合同\制式版\合同使用说明.md` (6628B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑦处置服务合同\示例版\⑦处置服务合同（示例版）.md` (21750B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑦处置服务合同\示例版\附件四-安全生产管理协议（示例版）.md` (3455B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑧劳务服务合同\制式版\⑧劳务服务合同（制式版）.md` (20175B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑧劳务服务合同\制式版\合同使用说明.md` (5072B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑧劳务服务合同\制式版\附件六-工作成果验收单（制式版）.md` (1025B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑧劳务服务合同\示例版\⑧劳务服务合同（示例版）.md` (19027B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑧劳务服务合同\示例版\附件一-甲方技术规范（示例版）.md` (1047B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑧劳务服务合同\示例版\附件三-工作条件与现场配合（示例版）.md` (1154B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑧劳务服务合同\示例版\附件二-劳务服务单价明细表（示例版）.md` (912B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑧劳务服务合同\示例版\附件六-工作成果验收单（示例版）.md` (809B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑨劳务派遣合同\制式版\合同使用说明.md` (4550B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑨劳务派遣合同\示例版\附件一-派遣岗位说明书（示例版）.md` (1140B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑩房屋土地租赁合同\制式版\合同使用说明.md` (6837B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑩房屋土地租赁合同\制式版\附件三-产权证明文件（制式版）.md` (1124B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑩房屋土地租赁合同\示例版\附件三-产权证明文件（示例版）.md` (712B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑩房屋土地租赁合同\示例版\附件二-租赁物平面图（示例版）.md` (700B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑪车辆设备租赁合同\制式版\合同使用说明.md` (5484B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑪车辆设备租赁合同\示例版\附表一-租赁物丢失损坏赔偿标准（示例版）.md` (964B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑪车辆设备租赁合同\示例版\附表二-租赁物维修标准（示例版）.md` (938B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑫物业服务合同\制式版\合同使用说明.md` (5346B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑬技术服务合同\制式版\合同使用说明.md` (5504B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑭保险合同\制式版\合同使用说明.md` (5537B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑮专业服务合同\制式版\合同使用说明.md` (11097B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑮专业服务合同\制式版\附件五-授权委托书（制式版）.md` (2980B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑮专业服务合同\示例版\附件五-授权委托书（示例版）.md` (1263B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑯综合采购框架合同\制式版\合同使用说明.md` (7429B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑯综合采购框架合同\制式版\附件一-标的物清单（制式版）.md` (2386B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑯综合采购框架合同\示例版\⑯综合采购框架合同（示例版）.md` (13373B, contract_mgmt)
- `contract_mgmt\03_合同模板\⑯综合采购框架合同\示例版\附件一-标的物清单（示例版）.md` (2118B, contract_mgmt)
- `finance\01_基础库\KPI指标说明.md` (957B, finance)
- `finance\01_基础库\报表模板库.md` (19185B, finance)
- `finance\01_基础库\数据源说明.md` (638B, finance)
- `finance\01_基础库\经营分析工作流SOP.md` (1062B, finance)
- `finance\01_基础库\经营管理工作区管理规则-v1.0.md` (6770B, finance)
- `finance\01_基础库\经营逃生舱手册.md` (1231B, finance)
- `finance\02_规则库\KPI动态仪表盘.md` (1096B, finance)
- `finance\02_规则库\可视化标准.md` (1070B, finance)
- `finance\02_规则库\异常数据阈值规则.md` (1989B, finance)
- `finance\02_规则库\成本结构分析模型.md` (12436B, finance)
- `finance\02_规则库\战略决策模拟.md` (1494B, finance)
- `finance\02_规则库\数据纠错与清洗规则.md` (15148B, finance)
- `finance\02_规则库\智能报告生成器.md` (1341B, finance)
- `finance\02_规则库\经营健康度模型.md` (2322B, finance)
- `finance\02_规则库\经营异常根因分析.md` (1387B, finance)
- `finance\02_规则库\营收预测模型.md` (12165B, finance)
- `finance\02_规则库\财务分析模型.md` (1059B, finance)
- `finance\03_经验库\异常案例库.md` (781B, finance)
- `finance\03_经验库\现金流预警案例.md` (1570B, finance)
- `finance\03_经验库\经营分析常见问题.md` (1631B, finance)
- `finance\03_经验库\经营改善案例.md` (1864B, finance)
- `finance\03_经验库\行业对标数据.md` (892B, finance)
- `procurement\01_基础库\五阶段采购流程SOP.md` (1884B, procurement)
- `procurement\01_基础库\供应商报价行为库.md` (1336B, procurement)
- `procurement\01_基础库\供应商能力画像模板.md` (1541B, procurement)
- `procurement\01_基础库\公司资质与许可清单.md` (1269B, procurement)
- `procurement\01_基础库\原材料价格指数API配置.md` (1259B, procurement)
- `procurement\01_基础库\参数逻辑校验库.md` (1957B, procurement)
- `procurement\01_基础库\国产替代品牌库.md` (1641B, procurement)
- `procurement\01_基础库\整改跟踪记录.md` (936B, procurement)
- `procurement\01_基础库\联合体伙伴库.md` (824B, procurement)
- `procurement\01_基础库\采购品类编码.md` (1595B, procurement)
- `procurement\01_基础库\采购管理工作区管理规则-v2.0.md` (6981B, procurement)
- `procurement\01_基础库\采购需求审查引擎v2.0.md` (9712B, procurement)
- `procurement\01_基础库\采购需求审查引擎v3.0.md` (15091B, procurement)
- `procurement\01_基础库\采购需求审查能力增强方案.md` (8553B, procurement)
- `procurement\01_基础库\采购需求提报与AI预审工作流.md` (7633B, procurement)
- `procurement\01_基础库\采购需求表差距分析与改造建议.md` (5704B, procurement)
- `procurement\02_规则库\五大采购方式完整对比.md` (7156B, procurement)
- `procurement\02_规则库\供应商绩效考核细则.md` (2182B, procurement)
- `procurement\02_规则库\供应商能力评估矩阵.md` (8603B, procurement)
- `procurement\02_规则库\供应商评价标准.md` (3237B, procurement)
- `procurement\02_规则库\供应商评估标准.md` (1558B, procurement)
- `procurement\02_规则库\动态比价权重模型.md` (2414B, procurement)
- `procurement\02_规则库\参数冲突解决方案库.md` (1589B, procurement)
- `procurement\02_规则库\地区特殊资质要求库.md` (1664B, procurement)
- `procurement\02_规则库\废标无效响应模式库.md` (1069B, procurement)
- `procurement\02_规则库\投标人资质要求对照表.md` (18240B, procurement)
- `procurement\02_规则库\控制价计算模型.md` (1028B, procurement)
- `procurement\02_规则库\智能供应商推荐引擎.md` (948B, procurement)
- `procurement\02_规则库\比价标准.md` (2128B, procurement)
- `procurement\02_规则库\直接采购唯一性论证模板.md` (1044B, procurement)
- `procurement\02_规则库\知识库与制度法规一致性检查报告.md` (5323B, procurement)
- `procurement\02_规则库\紧急采购条款模板.md` (835B, procurement)
- `procurement\02_规则库\评分标准模板库.md` (3678B, procurement)
- `procurement\02_规则库\评分标准解析模板.md` (2017B, procurement)
- `procurement\02_规则库\评审专家抽取与回避规则.md` (888B, procurement)
- `procurement\02_规则库\资质关联推理库.md` (2595B, procurement)
- `procurement\02_规则库\邀请招标供应商核查清单.md` (794B, procurement)
- `procurement\02_规则库\采购台账字段规范.md` (3137B, procurement)
- `procurement\02_规则库\采购合同风险条款库.md` (1928B, procurement)
- `procurement\02_规则库\采购合同风险矩阵.md` (16334B, procurement)
- `procurement\02_规则库\采购合规审查清单.md` (4741B, procurement)
- `procurement\02_规则库\采购商机监控配置.md` (1319B, procurement)
- `procurement\02_规则库\采购文件模板索引.md` (7660B, procurement)
- `procurement\02_规则库\采购方式决策树.md` (1855B, procurement)
- `procurement\02_规则库\采购管理制度精要.md` (6303B, procurement)
- `procurement\02_规则库\采购谈判策略库.md` (1897B, procurement)
- `procurement\02_规则库\采购趋势预测模型.md` (1020B, procurement)
- `procurement\02_规则库\采购风险预警体系.md` (1074B, procurement)
- `procurement\02_规则库\金额阈值与审批路径.md` (4211B, procurement)
- `procurement\02_规则库\非招标方式采购规则.md` (5039B, procurement)
- `procurement\03_经验库\价格谈判策略库.md` (13972B, procurement)
- `procurement\03_经验库\供应商档案管理流程.md` (4229B, procurement)
- `procurement\03_经验库\供应商风险事件库.md` (1876B, procurement)
- `procurement\03_经验库\用户偏好记忆库.md` (879B, procurement)
- `procurement\03_经验库\知识库变更日志.md` (558B, procurement)
- `procurement\03_经验库\资质争议处理库.md` (2739B, procurement)
- `procurement\03_经验库\采购价格基准库.md` (22421B, procurement)
- `procurement\03_经验库\采购合规审查流程.md` (6118B, procurement)
- `procurement\03_经验库\采购失败案例库.md` (804B, procurement)
- `procurement\03_经验库\采购常见问题与对策.md` (2097B, procurement)
- `procurement\03_经验库\采购文件常见错误库.md` (4789B, procurement)
- `procurement\03_经验库\采购谈判案例库.md` (939B, procurement)
- `procurement\03_经验库\采购降本案例库.md` (12336B, procurement)
- `procurement\03_经验库\采购需求审查案例库.md` (2743B, procurement)
- `procurement\04_模板\公开招标采购需求表模板.md` (3714B, procurement)
- `procurement\04_模板\评审报告标准模板.md` (4613B, procurement)
- `procurement\04_模板\谈判文件标准结构.md` (4437B, procurement)
- `procurement\05_制度法规\公司_采购评审专家和评审专家库管理规定.md` (20778B, procurement)
- `procurement\05_制度法规\雄安北排公司_采购管理办法.md` (23941B, procurement)
- `procurement\02_规则库\法规库\采购合规红线手册.md` (5586B, procurement)
- `procurement\05_制度法规\1.采购管理办法\供应商年度评价分数汇总表.md` (4922B, procurement)
- `procurement\05_制度法规\2.招标管理规定\1.采购需求文件\1.招标\1.公开招标\采购需求变更函.md` (2276B, procurement)

### Zombie（0 个）


