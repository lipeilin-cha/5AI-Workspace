# 知识版图 — WinClaw v1.5 Phase 4.1
**生成时间**: 2026-07-26 10:24:25

## 全局概览
| 指标 | 数值 |
|:---|---:|
| 总节点 | 462 |
| 总边数 | 63 |
| 集群数 | 4 |

### 六大集群统计

| 集群 | 域 | 节点数 | 着色 |
|:---:|:---|---:|:---:|
| 🟦 合同 | contract_mgmt | 271 | #d4e6f1 |
| 🟩 采购 | procurement | 107 | #d5f5e3 |
| 🟥 投标 | bidding | 54 | #fadbd8 |
| 🟧 经营 | finance | 30 | #fdebd0 |

**边强度**: 强(F1≥0.7)=63 | 弱(0.4≤F1<0.7)=0

**图例**:
- 🟦 合同管理 | 🟩 采购管理 | 🟥 投标管理 | 🟧 经营分析
- 实线: 强关联 (F1≥0.7) | 虚线: 弱关联 (F1 0.4-0.7)
- 当前展示 Top-100 节点（按连通度排序），完整 462 节点见拓扑源文件

## Mermaid 全景图

```mermaid
graph LR

    公司信息["公司信息"]
    style 公司信息 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    历史投标索引["历史投标索引"]
    style 历史投标索引 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    商机品类匹配["商机品类匹配"]
    style 商机品类匹配 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    资质证书管理["资质证书管理"]
    style 资质证书管理 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    资质证书自动预警系统["资质证书自动预警系统"]
    style 资质证书自动预警系统 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    中标概率评估模型["中标概率评估模型"]
    style 中标概率评估模型 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    投标风险评估模型["投标风险评估模型"]
    style 投标风险评估模型 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    招标文件解析老板核验清单模板["招标文件解析-老板核验清单模板"]
    style 招标文件解析老板核验清单模板 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    智能标书辅助系统["智能标书辅助系统"]
    style 智能标书辅助系统 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    标书提交前合规审查引擎["标书提交前合规审查引擎"]
    style 标书提交前合规审查引擎 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    标书自我检查与风险防控引擎["标书自我检查与风险防控引擎"]
    style 标书自我检查与风险防控引擎 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    标前评分与策略分析引擎["标前评分与策略分析引擎"]
    style 标前评分与策略分析引擎 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    河北省双盲评审规则["河北省双盲评审规则"]
    style 河北省双盲评审规则 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    资质证书管理_78["资质证书管理"]
    style 资质证书管理_78 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    资质证书自动预警系统_30["资质证书自动预警系统"]
    style 资质证书自动预警系统_30 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    中标分析库["中标分析库"]
    style 中标分析库 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    中标数据分析库["中标数据分析库"]
    style 中标数据分析库 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    投标复盘模板["投标复盘模板"]
    style 投标复盘模板 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    技术方案框架模板["技术方案框架模板"]
    style 技术方案框架模板 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    投标流程制度法规桥接表v10["投标流程-制度法规桥接表-v1.0"]
    style 投标流程制度法规桥接表v10 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    n11车辆设备租赁审核标准["11-车辆设备租赁审核标准"]
    style n11车辆设备租赁审核标准 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    n12物业服务审核标准["12-物业服务审核标准"]
    style n12物业服务审核标准 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    n13技术服务审核标准["13-技术服务审核标准"]
    style n13技术服务审核标准 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    n14保险合同审核标准["14-保险合同审核标准"]
    style n14保险合同审核标准 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    n15专业服务审核标准["15-专业服务审核标准"]
    style n15专业服务审核标准 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    n16综合采购审核标准["16-综合采购审核标准"]
    style n16综合采购审核标准 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    n①物资采购合同制式版["①物资采购合同（制式版）"]
    style n①物资采购合同制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件三任务单制式版["附件三-任务单（制式版）"]
    style 附件三任务单制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    n①物资采购合同示例版["①物资采购合同（示例版）"]
    style n①物资采购合同示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    n②设备采购合同制式版["②设备采购合同（制式版）"]
    style n②设备采购合同制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件五设备验收单制式版["附件五-设备验收单（制式版）"]
    style 附件五设备验收单制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件六培训计划与售后服务承诺书制式版["附件六-培训计划与售后服务承诺书（制式版"]
    style 附件六培训计划与售后服务承诺书制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件四安装调试方案制式版["附件四-安装调试方案（制式版）"]
    style 附件四安装调试方案制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件五设备验收单示例版["附件五-设备验收单（示例版）"]
    style 附件五设备验收单示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件六培训计划与售后服务承诺书示例版["附件六-培训计划与售后服务承诺书（示例版"]
    style 附件六培训计划与售后服务承诺书示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件四安装调试方案示例版["附件四-安装调试方案（示例版）"]
    style 附件四安装调试方案示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    n⑤检测技术服务合同制式版["⑤检测技术服务合同（制式版）"]
    style n⑤检测技术服务合同制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件一检测项目清单及单价制式版["附件一-检测项目清单及单价（制式版）"]
    style 附件一检测项目清单及单价制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件三检测报告模板制式版["附件三-检测报告模板（制式版）"]
    style 附件三检测报告模板制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件二检测标准与方法制式版["附件二-检测标准与方法（制式版）"]
    style 附件二检测标准与方法制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件五在线监测设备清单及运维要求制式版["附件五-在线监测设备清单及运维要求（制式"]
    style 附件五在线监测设备清单及运维要求制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件五安全生产管理协议制式版["附件五-安全生产管理协议（制式版）"]
    style 附件五安全生产管理协议制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件一服务水平协议SLA制式版["附件一-服务水平协议SLA（制式版）"]
    style 附件一服务水平协议SLA制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件三验收标准及流程制式版["附件三-验收标准及流程（制式版）"]
    style 附件三验收标准及流程制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件四知识产权及数据安全条款制式版["附件四-知识产权及数据安全条款（制式版）"]
    style 附件四知识产权及数据安全条款制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件一服务水平协议SLA示例版["附件一-服务水平协议SLA（示例版）"]
    style 附件一服务水平协议SLA示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件三验收标准及流程示例版["附件三-验收标准及流程（示例版）"]
    style 附件三验收标准及流程示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件四知识产权及数据安全条款示例版["附件四-知识产权及数据安全条款（示例版）"]
    style 附件四知识产权及数据安全条款示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    雄安京水_合同管理办法2025["雄安京水_合同管理办法-2025"]
    style 雄安京水_合同管理办法2025 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    雄安北排_合同管理办法2025["雄安北排_合同管理办法-2025"]
    style 雄安北排_合同管理办法2025 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    KPI指标说明["KPI指标说明"]
    style KPI指标说明 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    报表模板库["报表模板库"]
    style 报表模板库 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    数据源说明["数据源说明"]
    style 数据源说明 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    经营分析工作流SOP["经营分析工作流SOP"]
    style 经营分析工作流SOP fill:#fdebd0,stroke:#e67e22,stroke-width:2
    经营管理工作区管理规则v10["经营管理工作区管理规则-v1.0"]
    style 经营管理工作区管理规则v10 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    经营逃生舱手册["经营逃生舱手册"]
    style 经营逃生舱手册 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    KPI动态仪表盘["KPI动态仪表盘"]
    style KPI动态仪表盘 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    可视化标准["可视化标准"]
    style 可视化标准 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    战略决策模拟["战略决策模拟"]
    style 战略决策模拟 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    数据纠错与清洗规则["数据纠错与清洗规则"]
    style 数据纠错与清洗规则 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    智能报告生成器["智能报告生成器"]
    style 智能报告生成器 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    经营健康度模型["经营健康度模型"]
    style 经营健康度模型 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    经营异常根因分析["经营异常根因分析"]
    style 经营异常根因分析 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    财务分析模型["财务分析模型"]
    style 财务分析模型 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    预警分级响应机制["预警分级响应机制"]
    style 预警分级响应机制 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    FAQ["FAQ"]
    style FAQ fill:#fdebd0,stroke:#e67e22,stroke-width:2
    历史报告索引["历史报告索引"]
    style 历史报告索引 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    现金流预警案例["现金流预警案例"]
    style 现金流预警案例 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    经营分析常见问题["经营分析常见问题"]
    style 经营分析常见问题 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    经营改善案例["经营改善案例"]
    style 经营改善案例 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    供应商分级体系["供应商分级体系"]
    style 供应商分级体系 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    供应商能力画像模板["供应商能力画像模板"]
    style 供应商能力画像模板 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    公司信息_63["公司信息"]
    style 公司信息_63 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    历史采购价格索引["历史采购价格索引"]
    style 历史采购价格索引 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    术语与定义["术语与定义"]
    style 术语与定义 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购品类编码["采购品类编码"]
    style 采购品类编码 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购需求审查引擎v20["采购需求审查引擎v2.0"]
    style 采购需求审查引擎v20 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购需求审核清单v30["采购需求审核清单v3.0"]
    style 采购需求审核清单v30 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购需求提报与AI预审工作流["采购需求提报与AI预审工作流"]
    style 采购需求提报与AI预审工作流 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购需求表["采购需求表"]
    style 采购需求表 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购需求表差距分析与改造建议["采购需求表差距分析与改造建议"]
    style 采购需求表差距分析与改造建议 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    供应商能力评估矩阵["供应商能力评估矩阵"]
    style 供应商能力评估矩阵 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    供应商评价标准["供应商评价标准"]
    style 供应商评价标准 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    动态比价权重模型["动态比价权重模型"]
    style 动态比价权重模型 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    围标检测规则与案例["围标检测规则与案例"]
    style 围标检测规则与案例 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    市场行情数据源["市场行情数据源"]
    style 市场行情数据源 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    评分标准解析模板["评分标准解析模板"]
    style 评分标准解析模板 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    评审专家抽取与回避规则["评审专家抽取与回避规则"]
    style 评审专家抽取与回避规则 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购台账字段规范["采购台账字段规范"]
    style 采购台账字段规范 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购文件模板索引["采购文件模板索引"]
    style 采购文件模板索引 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    金额阈值与审批路径["金额阈值与审批路径"]
    style 金额阈值与审批路径 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    价格谈判策略库["价格谈判策略库"]
    style 价格谈判策略库 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    供应商知识图谱数据模型["供应商知识图谱数据模型"]
    style 供应商知识图谱数据模型 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    比价案例库["比价案例库"]
    style 比价案例库 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购价格基准库["采购价格基准库"]
    style 采购价格基准库 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购合规审查流程["采购合规审查流程"]
    style 采购合规审查流程 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    供应商年度评价分数汇总表["供应商年度评价分数汇总表"]
    style 供应商年度评价分数汇总表 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购需求表_99["采购需求表"]
    style 采购需求表_99 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购价格基准库_3["采购价格基准库"]
    style 采购价格基准库_3 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购助手KNOWLEDGE_MOCv10["采购助手-KNOWLEDGE_MOC-v"]
    style 采购助手KNOWLEDGE_MOCv10 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购价格基准库_3 --|1.00| 采购价格基准库
    公司信息 --|1.00| 公司信息_63
    资质证书管理 --|1.00| 资质证书管理_78
    资质证书自动预警系统 --|1.00| 资质证书自动预警系统_30
    雄安京水_合同管理办法2025 --|0.96| 雄安北排_合同管理办法2025
    n11车辆设备租赁审核标准 --|0.86| n13技术服务审核标准
    n11车辆设备租赁审核标准 --|0.86| n15专业服务审核标准
    n11车辆设备租赁审核标准 --|0.85| n12物业服务审核标准
    n11车辆设备租赁审核标准 --|0.85| n16综合采购审核标准
    n11车辆设备租赁审核标准 --|0.85| n14保险合同审核标准
    n12物业服务审核标准 --|0.88| n15专业服务审核标准
    n12物业服务审核标准 --|0.88| n13技术服务审核标准
    n12物业服务审核标准 --|0.86| n16综合采购审核标准
    n12物业服务审核标准 --|0.85| n14保险合同审核标准
    n13技术服务审核标准 --|0.88| n15专业服务审核标准
    n13技术服务审核标准 --|0.86| n16综合采购审核标准
    n13技术服务审核标准 --|0.85| n14保险合同审核标准
    n14保险合同审核标准 --|0.85| n15专业服务审核标准
    n14保险合同审核标准 --|0.84| n16综合采购审核标准
    n15专业服务审核标准 --|0.86| n16综合采购审核标准
    n①物资采购合同制式版 --|0.66| n②设备采购合同制式版
    n①物资采购合同制式版 --|0.59| n①物资采购合同示例版
    附件五设备验收单制式版 --|0.67| 附件五设备验收单示例版
    附件六培训计划与售后服务承诺书制式版 --|0.83| 附件六培训计划与售后服务承诺书示例版
    附件四安装调试方案制式版 --|0.58| 附件四安装调试方案示例版
    附件一服务水平协议SLA制式版 --|0.71| 附件三验收标准及流程制式版
    附件一服务水平协议SLA制式版 --|0.67| 附件四知识产权及数据安全条款制式版
    附件三验收标准及流程制式版 --|0.71| 附件四知识产权及数据安全条款制式版
    附件一服务水平协议SLA示例版 --|0.73| 附件三验收标准及流程示例版
    附件一服务水平协议SLA示例版 --|0.68| 附件四知识产权及数据安全条款示例版
    附件三验收标准及流程示例版 --|0.72| 附件四知识产权及数据安全条款示例版
    采购需求表 --|1.00| 采购需求表_99
```

## 单域子图
### 合同（271 节点）

```mermaid
graph LR

    n11车辆设备租赁审核标准["11-车辆设备租赁审核标准"]
    style n11车辆设备租赁审核标准 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    n12物业服务审核标准["12-物业服务审核标准"]
    style n12物业服务审核标准 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    n13技术服务审核标准["13-技术服务审核标准"]
    style n13技术服务审核标准 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    n14保险合同审核标准["14-保险合同审核标准"]
    style n14保险合同审核标准 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    n15专业服务审核标准["15-专业服务审核标准"]
    style n15专业服务审核标准 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    n16综合采购审核标准["16-综合采购审核标准"]
    style n16综合采购审核标准 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    n①物资采购合同制式版["①物资采购合同（制式版）"]
    style n①物资采购合同制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件三任务单制式版["附件三-任务单（制式版）"]
    style 附件三任务单制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    n①物资采购合同示例版["①物资采购合同（示例版）"]
    style n①物资采购合同示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    n②设备采购合同制式版["②设备采购合同（制式版）"]
    style n②设备采购合同制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件五设备验收单制式版["附件五-设备验收单（制式版）"]
    style 附件五设备验收单制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件六培训计划与售后服务承诺书制式版["附件六-培训计划与售后服务承诺书（制式版）"]
    style 附件六培训计划与售后服务承诺书制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件四安装调试方案制式版["附件四-安装调试方案（制式版）"]
    style 附件四安装调试方案制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件五设备验收单示例版["附件五-设备验收单（示例版）"]
    style 附件五设备验收单示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件六培训计划与售后服务承诺书示例版["附件六-培训计划与售后服务承诺书（示例版）"]
    style 附件六培训计划与售后服务承诺书示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件四安装调试方案示例版["附件四-安装调试方案（示例版）"]
    style 附件四安装调试方案示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    n⑤检测技术服务合同制式版["⑤检测技术服务合同（制式版）"]
    style n⑤检测技术服务合同制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件一检测项目清单及单价制式版["附件一-检测项目清单及单价（制式版）"]
    style 附件一检测项目清单及单价制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件三检测报告模板制式版["附件三-检测报告模板（制式版）"]
    style 附件三检测报告模板制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件二检测标准与方法制式版["附件二-检测标准与方法（制式版）"]
    style 附件二检测标准与方法制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件五在线监测设备清单及运维要求制式版["附件五-在线监测设备清单及运维要求（制式版）"]
    style 附件五在线监测设备清单及运维要求制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件六结算确认单制式版["附件六-结算确认单（制式版）"]
    style 附件六结算确认单制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件四检测报告异议处理流程制式版["附件四-检测报告异议处理流程（制式版）"]
    style 附件四检测报告异议处理流程制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    n⑤检测技术服务合同示例版["⑤检测技术服务合同（示例版）"]
    style n⑤检测技术服务合同示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件一检测项目清单及单价示例版["附件一-检测项目清单及单价（示例版）"]
    style 附件一检测项目清单及单价示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件三检测报告模板示例版["附件三-检测报告模板（示例版）"]
    style 附件三检测报告模板示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件二检测标准与方法示例版["附件二-检测标准与方法（示例版）"]
    style 附件二检测标准与方法示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件五在线监测设备清单及运维要求示例版["附件五-在线监测设备清单及运维要求（示例版）"]
    style 附件五在线监测设备清单及运维要求示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件六结算确认单示例版["附件六-结算确认单（示例版）"]
    style 附件六结算确认单示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件四检测报告异议处理流程示例版["附件四-检测报告异议处理流程（示例版）"]
    style 附件四检测报告异议处理流程示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件四安全生产管理协议制式版["附件四-安全生产管理协议（制式版）"]
    style 附件四安全生产管理协议制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件四安全生产管理协议示例版["附件四-安全生产管理协议（示例版）"]
    style 附件四安全生产管理协议示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件二技术标准与验收规范制式版["附件二-技术标准与验收规范（制式版）"]
    style 附件二技术标准与验收规范制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件二技术标准与验收规范示例版["附件二-技术标准与验收规范（示例版）"]
    style 附件二技术标准与验收规范示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件一甲方技术规范制式版["附件一-甲方技术规范（制式版）"]
    style 附件一甲方技术规范制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件五安全生产管理协议制式版["附件五-安全生产管理协议（制式版）"]
    style 附件五安全生产管理协议制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件五安全生产管理协议示例版["附件五-安全生产管理协议（示例版）"]
    style 附件五安全生产管理协议示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    n⑨劳务派遣合同制式版["⑨劳务派遣合同（制式版）"]
    style n⑨劳务派遣合同制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    n⑨劳务派遣合同示例版["⑨劳务派遣合同（示例版）"]
    style n⑨劳务派遣合同示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    ⑩房屋土地租赁合同制式版["⑩房屋土地租赁合同（制式版）"]
    style ⑩房屋土地租赁合同制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    ⑩房屋土地租赁合同示例版["⑩房屋土地租赁合同（示例版）"]
    style ⑩房屋土地租赁合同示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    ⑪车辆设备租赁合同制式版["⑪车辆设备租赁合同（制式版）"]
    style ⑪车辆设备租赁合同制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件一服务水平协议SLA制式版["附件一-服务水平协议SLA（制式版）"]
    style 附件一服务水平协议SLA制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件三验收标准及流程制式版["附件三-验收标准及流程（制式版）"]
    style 附件三验收标准及流程制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件四知识产权及数据安全条款制式版["附件四-知识产权及数据安全条款（制式版）"]
    style 附件四知识产权及数据安全条款制式版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件一服务水平协议SLA示例版["附件一-服务水平协议SLA（示例版）"]
    style 附件一服务水平协议SLA示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件三验收标准及流程示例版["附件三-验收标准及流程（示例版）"]
    style 附件三验收标准及流程示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    附件四知识产权及数据安全条款示例版["附件四-知识产权及数据安全条款（示例版）"]
    style 附件四知识产权及数据安全条款示例版 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    雄安京水_合同管理办法2025["雄安京水_合同管理办法-2025"]
    style 雄安京水_合同管理办法2025 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    雄安北排_合同管理办法2025["雄安北排_合同管理办法-2025"]
    style 雄安北排_合同管理办法2025 fill:#d4e6f1,stroke:#2980b9,stroke-width:2
    雄安京水_合同管理办法2025 -->|0.96| 雄安北排_合同管理办法2025
    n11车辆设备租赁审核标准 -->|0.86| n13技术服务审核标准
    n11车辆设备租赁审核标准 -->|0.86| n15专业服务审核标准
    n11车辆设备租赁审核标准 -->|0.85| n12物业服务审核标准
    n11车辆设备租赁审核标准 -->|0.85| n16综合采购审核标准
    n11车辆设备租赁审核标准 -->|0.85| n14保险合同审核标准
    n12物业服务审核标准 -->|0.88| n15专业服务审核标准
    n12物业服务审核标准 -->|0.88| n13技术服务审核标准
    n12物业服务审核标准 -->|0.86| n16综合采购审核标准
    n12物业服务审核标准 -->|0.85| n14保险合同审核标准
    n13技术服务审核标准 -->|0.88| n15专业服务审核标准
    n13技术服务审核标准 -->|0.86| n16综合采购审核标准
    n13技术服务审核标准 -->|0.85| n14保险合同审核标准
    n14保险合同审核标准 -->|0.85| n15专业服务审核标准
    n14保险合同审核标准 -->|0.84| n16综合采购审核标准
    n15专业服务审核标准 -->|0.86| n16综合采购审核标准
    n①物资采购合同制式版 -->|0.66| n②设备采购合同制式版
    n①物资采购合同制式版 -->|0.59| n①物资采购合同示例版
    附件五设备验收单制式版 -->|0.67| 附件五设备验收单示例版
    附件六培训计划与售后服务承诺书制式版 -->|0.83| 附件六培训计划与售后服务承诺书示例版
    附件四安装调试方案制式版 -->|0.58| 附件四安装调试方案示例版
    n⑤检测技术服务合同制式版 -->|0.88| n⑤检测技术服务合同示例版
    附件一检测项目清单及单价制式版 -->|0.47| 附件一检测项目清单及单价示例版
    附件三检测报告模板制式版 -->|0.62| 附件三检测报告模板示例版
    附件二检测标准与方法制式版 -->|0.41| 附件二检测标准与方法示例版
    附件五在线监测设备清单及运维要求制式版 -->|0.76| 附件五在线监测设备清单及运维要求示例版
    附件六结算确认单制式版 -->|0.74| 附件六结算确认单示例版
    附件四检测报告异议处理流程制式版 -->|0.99| 附件四检测报告异议处理流程示例版
    附件四安全生产管理协议制式版 -->|0.81| 附件五安全生产管理协议制式版
    附件四安全生产管理协议示例版 -->|0.83| 附件五安全生产管理协议示例版
    附件二技术标准与验收规范制式版 -->|0.75| 附件二技术标准与验收规范示例版
    n⑨劳务派遣合同制式版 -->|0.89| n⑨劳务派遣合同示例版
    ⑩房屋土地租赁合同制式版 -->|0.72| ⑩房屋土地租赁合同示例版
    附件一服务水平协议SLA制式版 -->|0.71| 附件三验收标准及流程制式版
    附件一服务水平协议SLA制式版 -->|0.67| 附件四知识产权及数据安全条款制式版
    附件三验收标准及流程制式版 -->|0.71| 附件四知识产权及数据安全条款制式版
    附件一服务水平协议SLA示例版 -->|0.73| 附件三验收标准及流程示例版
    附件一服务水平协议SLA示例版 -->|0.68| 附件四知识产权及数据安全条款示例版
    附件三验收标准及流程示例版 -->|0.72| 附件四知识产权及数据安全条款示例版
```

**核心文件**（按连通度排序）:
- 11-车辆设备租赁审核标准 (degree=5)
- 12-物业服务审核标准 (degree=5)
- 13-技术服务审核标准 (degree=5)
- 14-保险合同审核标准 (degree=5)
- 15-专业服务审核标准 (degree=5)
- 16-综合采购审核标准 (degree=5)
- ①物资采购合同（制式版） (degree=2)
- 附件五-安全生产管理协议（制式版） (degree=2)

### 采购（107 节点）

```mermaid
graph LR

    五阶段采购流程SOP["五阶段采购流程SOP"]
    style 五阶段采购流程SOP fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    供应商分级体系["供应商分级体系"]
    style 供应商分级体系 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    供应商报价行为库["供应商报价行为库"]
    style 供应商报价行为库 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    供应商能力画像模板["供应商能力画像模板"]
    style 供应商能力画像模板 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    公司信息["公司信息"]
    style 公司信息 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    公司资质与许可清单["公司资质与许可清单"]
    style 公司资质与许可清单 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    历史采购价格索引["历史采购价格索引"]
    style 历史采购价格索引 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    各类型采购需求要素清单["各类型采购需求要素清单"]
    style 各类型采购需求要素清单 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    国产替代品牌库["国产替代品牌库"]
    style 国产替代品牌库 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    招标信息源清单["招标信息源清单"]
    style 招标信息源清单 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    整改跟踪记录["整改跟踪记录"]
    style 整改跟踪记录 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    术语与定义["术语与定义"]
    style 术语与定义 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    联合体伙伴库["联合体伙伴库"]
    style 联合体伙伴库 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购品类编码["采购品类编码"]
    style 采购品类编码 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购需求审查引擎v20["采购需求审查引擎v2.0"]
    style 采购需求审查引擎v20 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购需求审核清单v30["采购需求审核清单v3.0"]
    style 采购需求审核清单v30 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购需求提报与AI预审工作流["采购需求提报与AI预审工作流"]
    style 采购需求提报与AI预审工作流 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购需求表["采购需求表"]
    style 采购需求表 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购需求表差距分析与改造建议["采购需求表差距分析与改造建议"]
    style 采购需求表差距分析与改造建议 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    价格异常波动预警规则["价格异常波动预警规则"]
    style 价格异常波动预警规则 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    供应商绩效考核细则["供应商绩效考核细则"]
    style 供应商绩效考核细则 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    供应商能力评估矩阵["供应商能力评估矩阵"]
    style 供应商能力评估矩阵 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    供应商评价标准["供应商评价标准"]
    style 供应商评价标准 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    供应商评估标准["供应商评估标准"]
    style 供应商评估标准 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    动态比价权重模型["动态比价权重模型"]
    style 动态比价权重模型 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    围标检测规则与案例["围标检测规则与案例"]
    style 围标检测规则与案例 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    市场行情数据源["市场行情数据源"]
    style 市场行情数据源 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    控制价计算模型["控制价计算模型"]
    style 控制价计算模型 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    智能供应商推荐引擎["智能供应商推荐引擎"]
    style 智能供应商推荐引擎 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    评分标准解析模板["评分标准解析模板"]
    style 评分标准解析模板 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    评审专家抽取与回避规则["评审专家抽取与回避规则"]
    style 评审专家抽取与回避规则 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    资质关联推理库["资质关联推理库"]
    style 资质关联推理库 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购台账字段规范["采购台账字段规范"]
    style 采购台账字段规范 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购商机监控配置["采购商机监控配置"]
    style 采购商机监控配置 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购文件模板索引["采购文件模板索引"]
    style 采购文件模板索引 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购方式决策树["采购方式决策树"]
    style 采购方式决策树 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    金额阈值与审批路径["金额阈值与审批路径"]
    style 金额阈值与审批路径 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    价格谈判策略库["价格谈判策略库"]
    style 价格谈判策略库 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    供应商知识图谱数据模型["供应商知识图谱数据模型"]
    style 供应商知识图谱数据模型 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    比价案例库["比价案例库"]
    style 比价案例库 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    知识库变更日志["知识库变更日志"]
    style 知识库变更日志 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购价格基准库["采购价格基准库"]
    style 采购价格基准库 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购合规审查流程["采购合规审查流程"]
    style 采购合规审查流程 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购文件编制流程["采购文件编制流程"]
    style 采购文件编制流程 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购降本案例库["采购降本案例库"]
    style 采购降本案例库 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    谈判文件标准结构["谈判文件标准结构"]
    style 谈判文件标准结构 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    供应商年度评价分数汇总表["供应商年度评价分数汇总表"]
    style 供应商年度评价分数汇总表 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购需求表_99["采购需求表"]
    style 采购需求表_99 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购价格基准库_3["采购价格基准库"]
    style 采购价格基准库_3 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购助手KNOWLEDGE_MOCv10["采购助手-KNOWLEDGE_MOC-v1.0"]
    style 采购助手KNOWLEDGE_MOCv10 fill:#d5f5e3,stroke:#27ae60,stroke-width:2
    采购价格基准库_3 -->|1.00| 采购价格基准库
    采购需求表 -->|1.00| 采购需求表_99
```

**核心文件**（按连通度排序）:
- 采购价格基准库 (degree=1)
- 采购价格基准库 (degree=1)
- 采购需求表 (degree=1)
- 采购需求表 (degree=1)
- 围标检测规则与案例 (degree=0)
- 采购助手-KNOWLEDGE_MOC-v1.0 (degree=0)
- 术语与定义 (degree=0)
- 供应商能力评估矩阵 (degree=0)

### 投标（54 节点）

```mermaid
graph LR

    公司信息["公司信息"]
    style 公司信息 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    六阶段投标流程SOP["六阶段投标流程SOP"]
    style 六阶段投标流程SOP fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    历史投标索引["历史投标索引"]
    style 历史投标索引 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    商机品类匹配["商机品类匹配"]
    style 商机品类匹配 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    投标管理工作区管理规则v10["投标管理工作区管理规则-v1.0"]
    style 投标管理工作区管理规则v10 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    投标能力矩阵["投标能力矩阵"]
    style 投标能力矩阵 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    投标逃生舱手册["投标逃生舱手册"]
    style 投标逃生舱手册 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    招标信息源清单["招标信息源清单"]
    style 招标信息源清单 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    术语与定义["术语与定义"]
    style 术语与定义 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    资质证书_标准清单["资质证书_标准清单"]
    style 资质证书_标准清单 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    资质证书库["资质证书库"]
    style 资质证书库 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    资质证书管理["资质证书管理"]
    style 资质证书管理 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    资质证书自动预警系统["资质证书自动预警系统"]
    style 资质证书自动预警系统 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    中标概率评估模型["中标概率评估模型"]
    style 中标概率评估模型 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    中标趋势预测模型["中标趋势预测模型"]
    style 中标趋势预测模型 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    历史中标价格趋势模型["历史中标价格趋势模型"]
    style 历史中标价格趋势模型 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    围标检测规则与案例["围标检测规则与案例"]
    style 围标检测规则与案例 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    投标决策树["投标决策树"]
    style 投标决策树 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    投标决策模型["投标决策模型"]
    style 投标决策模型 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    投标报价决策模型["投标报价决策模型"]
    style 投标报价决策模型 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    投标风险评估模型["投标风险评估模型"]
    style 投标风险评估模型 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    招标投标法律要点速查["招标投标法律要点速查"]
    style 招标投标法律要点速查 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    招标文件解析智能综合结论模板["招标文件解析-智能综合结论模板"]
    style 招标文件解析智能综合结论模板 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    招标文件解析老板核验清单模板["招标文件解析-老板核验清单模板"]
    style 招标文件解析老板核验清单模板 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    智能标书辅助系统["智能标书辅助系统"]
    style 智能标书辅助系统 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    标书交叉校验规则库["标书交叉校验规则库"]
    style 标书交叉校验规则库 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    标书提交前全面检查清单模板["标书提交前全面检查清单模板"]
    style 标书提交前全面检查清单模板 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    标书提交前合规审查引擎["标书提交前合规审查引擎"]
    style 标书提交前合规审查引擎 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    标书自我检查与风险防控引擎["标书自我检查与风险防控引擎"]
    style 标书自我检查与风险防控引擎 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    标前评分与策略分析引擎["标前评分与策略分析引擎"]
    style 标前评分与策略分析引擎 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    河北省双盲评审规则["河北省双盲评审规则"]
    style 河北省双盲评审规则 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    竞争对手情报分析模板["竞争对手情报分析模板"]
    style 竞争对手情报分析模板 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    竞争对手自动监测系统["竞争对手自动监测系统"]
    style 竞争对手自动监测系统 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    评标办法解析["评标办法解析"]
    style 评标办法解析 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    资质证书管理_78["资质证书管理"]
    style 资质证书管理_78 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    资质证书自动预警系统_30["资质证书自动预警系统"]
    style 资质证书自动预警系统_30 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    FAQ["FAQ"]
    style FAQ fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    中标分析库["中标分析库"]
    style 中标分析库 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    中标数据分析库["中标数据分析库"]
    style 中标数据分析库 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    失标教训库["失标教训库"]
    style 失标教训库 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    废标真实案例库["废标真实案例库"]
    style 废标真实案例库 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    投标复盘模板["投标复盘模板"]
    style 投标复盘模板 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    投标常见问题与对策["投标常见问题与对策"]
    style 投标常见问题与对策 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    投标案例库["投标案例库"]
    style 投标案例库 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    商务偏离表模板["商务偏离表模板"]
    style 商务偏离表模板 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    技术方案框架模板["技术方案框架模板"]
    style 技术方案框架模板 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    标书封面与目录模板["标书封面与目录模板"]
    style 标书封面与目录模板 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    中华人民共和国招标投标法["中华人民共和国招标投标法"]
    style 中华人民共和国招标投标法 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    投标流程制度法规桥接表v10["投标流程-制度法规桥接表-v1.0"]
    style 投标流程制度法规桥接表v10 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    投标管理知识图谱MOCv10["投标管理知识图谱MOC-v1.0"]
    style 投标管理知识图谱MOCv10 fill:#fadbd8,stroke:#e74c3c,stroke-width:2
    资质证书管理 -->|1.00| 资质证书管理_78
    资质证书自动预警系统 -->|1.00| 资质证书自动预警系统_30
```

**核心文件**（按连通度排序）:
- 资质证书管理 (degree=1)
- 资质证书自动预警系统 (degree=1)
- 资质证书管理 (degree=1)
- 资质证书自动预警系统 (degree=1)
- 中标数据分析库 (degree=0)
- 投标复盘模板 (degree=0)
- 投标风险评估模型 (degree=0)
- 历史投标索引 (degree=0)

### 经营（30 节点）

```mermaid
graph LR

    KPI指标体系["KPI指标体系"]
    style KPI指标体系 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    KPI指标说明["KPI指标说明"]
    style KPI指标说明 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    公司信息["公司信息"]
    style 公司信息 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    报表模板库["报表模板库"]
    style 报表模板库 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    数据字典["数据字典"]
    style 数据字典 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    数据源说明["数据源说明"]
    style 数据源说明 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    术语与定义["术语与定义"]
    style 术语与定义 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    经营分析工作流SOP["经营分析工作流SOP"]
    style 经营分析工作流SOP fill:#fdebd0,stroke:#e67e22,stroke-width:2
    经营管理工作区管理规则v10["经营管理工作区管理规则-v1.0"]
    style 经营管理工作区管理规则v10 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    经营逃生舱手册["经营逃生舱手册"]
    style 经营逃生舱手册 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    KPI动态仪表盘["KPI动态仪表盘"]
    style KPI动态仪表盘 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    可视化标准["可视化标准"]
    style 可视化标准 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    异常数据阈值规则["异常数据阈值规则"]
    style 异常数据阈值规则 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    成本结构分析模型["成本结构分析模型"]
    style 成本结构分析模型 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    战略决策模拟["战略决策模拟"]
    style 战略决策模拟 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    数据纠错与清洗规则["数据纠错与清洗规则"]
    style 数据纠错与清洗规则 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    智能报告生成器["智能报告生成器"]
    style 智能报告生成器 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    经营健康度模型["经营健康度模型"]
    style 经营健康度模型 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    经营异常根因分析["经营异常根因分析"]
    style 经营异常根因分析 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    营收预测模型["营收预测模型"]
    style 营收预测模型 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    财务分析模型["财务分析模型"]
    style 财务分析模型 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    预警分级响应机制["预警分级响应机制"]
    style 预警分级响应机制 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    FAQ["FAQ"]
    style FAQ fill:#fdebd0,stroke:#e67e22,stroke-width:2
    历史报告索引["历史报告索引"]
    style 历史报告索引 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    异常案例库["异常案例库"]
    style 异常案例库 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    现金流预警案例["现金流预警案例"]
    style 现金流预警案例 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    经营分析常见问题["经营分析常见问题"]
    style 经营分析常见问题 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    经营改善案例["经营改善案例"]
    style 经营改善案例 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    行业对标数据["行业对标数据"]
    style 行业对标数据 fill:#fdebd0,stroke:#e67e22,stroke-width:2
    经营分析知识图谱MOCv10["经营分析知识图谱MOC-v1.0"]
    style 经营分析知识图谱MOCv10 fill:#fdebd0,stroke:#e67e22,stroke-width:2
```

**核心文件**（按连通度排序）:
- KPI指标说明 (degree=0)
- 经营管理工作区管理规则-v1.0 (degree=0)
- 财务分析模型 (degree=0)
- 经营异常根因分析 (degree=0)
- 战略决策模拟 (degree=0)
- 历史报告索引 (degree=0)
- 智能报告生成器 (degree=0)
- 数据源说明 (degree=0)

---
*WinClaw v1.5 graph_visualizer · 知识版图*