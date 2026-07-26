# 潜在冲突预警报告 — WinClaw v1.5 Phase 3
**生成时间**: 2026-07-26 09:58:00

**声明**: 本报告仅预警，不构成 ADR。冲突裁定权归 Phase 2 arbitrator。

**拓扑规模**: 462 节点, 63 边
**已处理冲突**: 66 项 (Phase 2)

## 准冲突对（Cosine > 0.85 且同域）

| # | 域 | 文件A | 文件B | Cosine | F1 | 精度 |
|:---:|:---:|:---|:---|---:|:---:|:---:|
| 1 | procurement | 采购需求表.md | 采购需求表.md | 1.0000 | 1.0000 | 1.0000 |
| 2 | procurement | 采购价格基准库.md | 采购价格基准库.md | 0.9977 | 0.9953 | 0.9928 |
| 3 | contract_mgmt | 附件四-检测报告异议处理流程（制式版）.md | 附件四-检测报告异议处理流程（示例版）.md | 0.9945 | 0.9898 | 0.9893 |
| 4 | contract_mgmt | 雄安京水_合同管理办法-2025.md | 雄安北排_合同管理办法-2025.md | 0.9582 | 0.9463 | 0.9317 |
| 5 | contract_mgmt | 12-物业服务审核标准.md | 15-专业服务审核标准.md | 0.8847 | 0.8955 | 0.8937 |
| 6 | contract_mgmt | 13-技术服务审核标准.md | 15-专业服务审核标准.md | 0.8838 | 0.8951 | 0.8910 |
| 7 | contract_mgmt | 12-物业服务审核标准.md | 13-技术服务审核标准.md | 0.8750 | 0.8914 | 0.8936 |
| 8 | contract_mgmt | 11-车辆设备租赁审核标准.md | 13-技术服务审核标准.md | 0.8568 | 0.8783 | 0.8727 |
| 9 | contract_mgmt | 12-物业服务审核标准.md | 16-综合采购审核标准.md | 0.8562 | 0.8652 | 0.8626 |
| 10 | contract_mgmt | 15-专业服务审核标准.md | 16-综合采购审核标准.md | 0.8558 | 0.8635 | 0.8627 |
| 11 | contract_mgmt | 11-车辆设备租赁审核标准.md | 15-专业服务审核标准.md | 0.8557 | 0.8736 | 0.8641 |
| 12 | contract_mgmt | 13-技术服务审核标准.md | 16-综合采购审核标准.md | 0.8552 | 0.8636 | 0.8589 |
| 13 | contract_mgmt | 13-技术服务审核标准.md | 14-保险合同审核标准.md | 0.8547 | 0.8681 | 0.8684 |
| 14 | contract_mgmt | 11-车辆设备租赁审核标准.md | 12-物业服务审核标准.md | 0.8539 | 0.8739 | 0.8662 |
| 15 | contract_mgmt | 11-车辆设备租赁审核标准.md | 16-综合采购审核标准.md | 0.8513 | 0.8691 | 0.8589 |

**建议操作**: 准冲突对可纳入下次大版本治理的候选范围

## 孤岛节点（degree ≤ 1）

| # | 域 | 文件 | Degree |
|:---:|:---:|:---|---:|
| 1 | bidding | 投标流程-制度法规桥接表-v1.0.md | 0 |
| 2 | bidding | 投标管理知识图谱MOC-v1.0.md | 0 |
| 3 | contract_mgmt | 合同审核-制度法规桥接表-v1.0.md | 0 |
| 4 | contract_mgmt | 合同管理知识图谱MOC-v1.0.md | 0 |
| 5 | finance | 经营分析知识图谱MOC-v1.0.md | 0 |
| 6 | procurement | KNOWLEDGE.md | 0 |
| 7 | procurement | 采购助手-KNOWLEDGE_MOC-v1.0.md | 0 |
| 8 | procurement | 采购流程-制度法规桥接表-v1.0.md | 0 |
| 9 | procurement | 采购管理知识图谱MOC-v1.0.md | 0 |
| 10 | bidding | 六阶段投标流程SOP.md | 0 |
| 11 | bidding | 历史投标索引.md | 0 |
| 12 | bidding | 商机品类匹配.md | 0 |
| 13 | bidding | 投标管理工作区管理规则-v1.0.md | 0 |
| 14 | bidding | 投标能力矩阵.md | 0 |
| 15 | bidding | 投标逃生舱手册.md | 0 |
| 16 | bidding | 招标信息源清单.md | 0 |
| 17 | bidding | 术语与定义.md | 0 |
| 18 | bidding | 中标概率评估模型.md | 0 |
| 19 | bidding | 中标趋势预测模型.md | 0 |
| 20 | bidding | 历史中标价格趋势模型.md | 0 |
| 21 | bidding | 废标条款清单.md | 0 |
| 22 | bidding | 投标决策树.md | 0 |
| 23 | bidding | 投标决策模型.md | 0 |
| 24 | bidding | 投标报价决策模型.md | 0 |
| 25 | bidding | 投标风险评估模型.md | 0 |
| 26 | bidding | 招标投标法律要点速查.md | 0 |
| 27 | bidding | 招标文件解析-智能综合结论模板.md | 0 |
| 28 | bidding | 招标文件解析-老板核验清单模板.md | 0 |
| 29 | bidding | 智能标书辅助系统.md | 0 |
| 30 | bidding | 标书交叉校验规则库.md | 0 |
| 31 | bidding | 标书提交前全面检查清单模板.md | 0 |
| 32 | bidding | 标书提交前合规审查引擎.md | 0 |
| 33 | bidding | 标书编制标准.md | 0 |
| 34 | bidding | 标书自我检查与风险防控引擎.md | 0 |
| 35 | bidding | 标前评分与策略分析引擎.md | 0 |
| 36 | bidding | 河北省双盲评审规则.md | 0 |
| 37 | bidding | 竞争对手情报分析模板.md | 0 |
| 38 | bidding | 竞争对手自动监测系统.md | 0 |
| 39 | bidding | 评标办法解析.md | 0 |
| 40 | bidding | 中标分析库.md | 0 |
| 41 | bidding | 中标数据分析库.md | 0 |
| 42 | bidding | 失标教训库.md | 0 |
| 43 | bidding | 废标真实案例库.md | 0 |
| 44 | bidding | 投标复盘模板.md | 0 |
| 45 | bidding | 投标常见问题与对策.md | 0 |
| 46 | bidding | 投标急救措施库.md | 0 |
| 47 | bidding | 投标案例库.md | 0 |
| 48 | bidding | 招标文件陷阱识别库.md | 0 |
| 49 | bidding | 商务偏离表模板.md | 0 |
| 50 | bidding | 技术方案框架模板.md | 0 |
| 51 | bidding | 标书封面与目录模板.md | 0 |
| 52 | contract_mgmt | 七阶段流程SOP.md | 0 |
| 53 | contract_mgmt | 合同分类与模板映射.md | 0 |
| 54 | contract_mgmt | 合同台账字段定义.md | 0 |
| 55 | contract_mgmt | 合同编码体系.md | 0 |
| 56 | contract_mgmt | 术语与定义.md | 0 |
| 57 | contract_mgmt | 合同审核合规审查引擎.md | 0 |
| 58 | contract_mgmt | 合同风险评估模型.md | 0 |
| 59 | contract_mgmt | 风险矩阵.md | 0 |
| 60 | contract_mgmt | FAQ.md | 0 |
| 61 | contract_mgmt | 供应商评级与知识图谱方案.md | 0 |
| 62 | contract_mgmt | 历史合同特征分析.md | 0 |
| 63 | contract_mgmt | 合同争议处理指南.md | 0 |
| 64 | contract_mgmt | 合同变更管理指南.md | 0 |
| 65 | contract_mgmt | 合同履行监控指南.md | 0 |
| 66 | contract_mgmt | 合同谈判要点.md | 0 |
| 67 | contract_mgmt | 审核案例库.md | 0 |
| 68 | contract_mgmt | 审核清单更新流程.md | 0 |
| 69 | contract_mgmt | 常见漏洞与对策.md | 0 |
| 70 | contract_mgmt | 合同编制信息收集卡.md | 0 |
| 71 | contract_mgmt | 北京排水集团_合同法律风险防范手册-2025.md | 0 |
| 72 | contract_mgmt | 合同法律风险防范培训_第一期.md | 0 |
| 73 | contract_mgmt | 合同法律风险防范培训_第二期.md | 0 |
| 74 | contract_mgmt | 01-物资采购审核标准.md | 0 |
| 75 | contract_mgmt | 02-设备采购审核标准.md | 0 |
| 76 | contract_mgmt | 03-设备维修审核标准.md | 0 |
| 77 | contract_mgmt | 04-零星工程维修审核标准.md | 0 |
| 78 | contract_mgmt | 05-检测技术服务审核标准.md | 0 |
| 79 | contract_mgmt | 06-运输服务审核标准.md | 0 |
| 80 | contract_mgmt | 07-处置服务审核标准.md | 0 |
| 81 | contract_mgmt | 08-劳务服务审核标准.md | 0 |
| 82 | contract_mgmt | 09-劳务派遣审核标准.md | 0 |
| 83 | contract_mgmt | 10-房屋土地租赁审核标准.md | 0 |
| 84 | contract_mgmt | 17-安全生产管理协议审核标准.md | 0 |
| 85 | contract_mgmt | 合同法律定性对照表.md | 0 |
| 86 | contract_mgmt | 审核要点总览.md | 0 |
| 87 | contract_mgmt | 致命红线清单.md | 0 |
| 88 | contract_mgmt | 附件完整性检查清单.md | 0 |
| 89 | contract_mgmt | 公司内部管理办法.md | 0 |
| 90 | contract_mgmt | 合同法律风险防范手册.md | 0 |
| 91 | contract_mgmt | 核心法规要点.md | 0 |
| 92 | contract_mgmt | 法规索引.md | 0 |
| 93 | contract_mgmt | 安全生产管理协议（通用版·示例版）.md | 0 |
| 94 | contract_mgmt | 安全生产管理协议（通用版）.md | 0 |
| 95 | contract_mgmt | 安全生产管理协议（通用版）使用说明.md | 0 |
| 96 | contract_mgmt | 附件一-标的物清单（制式版）.md | 0 |
| 97 | contract_mgmt | 附件二-结算单（制式版）.md | 0 |
| 98 | contract_mgmt | 附件四-验收单（制式版）.md | 0 |
| 99 | contract_mgmt | 附件三-任务单（示例版）.md | 0 |
| 100 | contract_mgmt | 附件二-结算单（示例版）.md | 0 |
| 101 | contract_mgmt | 附件四-验收单（示例版）.md | 0 |
| 102 | contract_mgmt | 附件一-设备清单及报价（制式版）.md | 0 |
| 103 | contract_mgmt | 附件三-备品备件清单（制式版）.md | 0 |
| 104 | contract_mgmt | 附件二-设备技术规格书（制式版）.md | 0 |
| 105 | contract_mgmt | 附件一-设备清单及报价（示例版）.md | 0 |
| 106 | contract_mgmt | 附件三-备品备件清单（示例版）.md | 0 |
| 107 | contract_mgmt | 附件二-设备技术规格书（示例版）.md | 0 |
| 108 | contract_mgmt | 附件一-维修设备清单（含备件报价）.md | 0 |
| 109 | contract_mgmt | 附件七-巡检计划表与故障响应矩阵.md | 0 |
| 110 | contract_mgmt | 附件三-维修进度计划.md | 0 |
| 111 | contract_mgmt | 附件二-维修范围与技术标准.md | 0 |
| 112 | contract_mgmt | 附件五-安全生产管理协议.md | 0 |
| 113 | contract_mgmt | 附件八-维修验收单.md | 0 |
| 114 | contract_mgmt | 附件六-有限空间作业方案.md | 0 |
| 115 | contract_mgmt | 附件四-验收标准.md | 0 |
| 116 | contract_mgmt | ③设备维修合同（示例版）.md | 0 |
| 117 | contract_mgmt | 附件一-维修设备清单（示例版）.md | 0 |
| 118 | contract_mgmt | 附件七-巡检计划表与故障响应矩阵（示例版）.md | 0 |
| 119 | contract_mgmt | 附件三-维修进度计划（示例版）.md | 0 |
| 120 | contract_mgmt | 附件二-维修范围与技术标准（示例版）.md | 0 |
| 121 | contract_mgmt | 附件八-维修验收单（示例版）.md | 0 |
| 122 | contract_mgmt | 附件六-有限空间作业方案（示例版）.md | 0 |
| 123 | contract_mgmt | 附件四-验收标准（示例版）.md | 0 |
| 124 | contract_mgmt | ④零星工程维修合同（制式版）.md | 0 |
| 125 | contract_mgmt | 附件一-维修工程清单及单价（制式版）.md | 0 |
| 126 | contract_mgmt | 附件七-有限空间作业专项方案（制式版）.md | 0 |
| 127 | contract_mgmt | 附件三-安全文明施工协议（制式版）.md | 0 |
| 128 | contract_mgmt | 附件二-技术标准与验收规范（制式版）.md | 0 |
| 129 | contract_mgmt | 附件五-施工任务单（制式版）.md | 0 |
| 130 | contract_mgmt | 附件六-工程量确认单（制式版）.md | 0 |
| 131 | contract_mgmt | 附件四-工程质量保修书（制式版）.md | 0 |
| 132 | contract_mgmt | ④零星工程维修合同（示例版）.md | 0 |
| 133 | contract_mgmt | 附件一-维修工程清单及单价（示例版）.md | 0 |
| 134 | contract_mgmt | 附件七-有限空间作业专项方案（示例版）.md | 0 |
| 135 | contract_mgmt | 附件三-安全文明施工协议（示例版）.md | 0 |
| 136 | contract_mgmt | 附件二-技术标准与验收规范（示例版）.md | 0 |
| 137 | contract_mgmt | 附件五-施工任务单（示例版）.md | 0 |
| 138 | contract_mgmt | 附件六-工程量确认单（示例版）.md | 0 |
| 139 | contract_mgmt | 附件四-工程质量保修书（示例版）.md | 0 |
| 140 | contract_mgmt | 附件一-运输范围与路线（制式版）.md | 0 |
| 141 | contract_mgmt | 附件三-运输交接单（制式版）.md | 0 |
| 142 | contract_mgmt | 附件二-运输单价及费用说明（制式版）.md | 0 |
| 143 | contract_mgmt | 附件五-运输质量检查表（制式版）.md | 0 |
| 144 | contract_mgmt | ⑥运输服务合同（示例版）.md | 0 |
| 145 | contract_mgmt | 附件一-运输范围与路线（示例版）.md | 0 |
| 146 | contract_mgmt | 附件三-运输交接单（示例版）.md | 0 |
| 147 | contract_mgmt | 附件二-运输单价及费用说明（示例版）.md | 0 |
| 148 | contract_mgmt | 附件五-运输质量检查表（示例版）.md | 0 |
| 149 | contract_mgmt | 附件一-处置单价清单（制式版）.md | 0 |
| 150 | contract_mgmt | 附件七-处置方资质清单（制式版）.md | 0 |
| 151 | contract_mgmt | 附件三-处置物交接单（制式版）.md | 0 |
| 152 | contract_mgmt | 附件五-有限空间作业方案（制式版）.md | 0 |
| 153 | contract_mgmt | 附件一-处置单价清单（示例版）.md | 0 |
| 154 | contract_mgmt | 附件七-处置方资质清单（示例版）.md | 0 |
| 155 | contract_mgmt | 附件三-处置物交接单（示例版）.md | 0 |
| 156 | contract_mgmt | 附件五-有限空间作业方案（示例版）.md | 0 |
| 157 | contract_mgmt | 附件三-工作条件与现场配合（制式版）.md | 0 |
| 158 | contract_mgmt | 附件二-劳务服务单价明细表（制式版）.md | 0 |
| 159 | contract_mgmt | 附件六-工作成果验收单（制式版）.md | 0 |
| 160 | contract_mgmt | 附件四-特种作业人员证书清单（制式版）.md | 0 |
| 161 | contract_mgmt | 附件一-甲方技术规范（示例版）.md | 0 |
| 162 | contract_mgmt | 附件三-工作条件与现场配合（示例版）.md | 0 |
| 163 | contract_mgmt | 附件二-劳务服务单价明细表（示例版）.md | 0 |
| 164 | contract_mgmt | 附件六-工作成果验收单（示例版）.md | 0 |
| 165 | contract_mgmt | 附件四-特种作业人员证书清单（示例版）.md | 0 |
| 166 | contract_mgmt | 附件一-派遣岗位说明书（制式版）.md | 0 |
| 167 | contract_mgmt | 附件二-派遣人员名册（制式版）.md | 0 |
| 168 | contract_mgmt | 附件一-派遣岗位说明书（示例版）.md | 0 |
| 169 | contract_mgmt | 附件二-派遣人员名册（示例版）.md | 0 |
| 170 | contract_mgmt | 附件一-租赁物交割清单（制式版）.md | 0 |
| 171 | contract_mgmt | 附件三-产权证明文件（制式版）.md | 0 |
| 172 | contract_mgmt | 附件二-租赁物平面图（制式版）.md | 0 |
| 173 | contract_mgmt | 附件一-租赁物交割清单（示例版）.md | 0 |
| 174 | contract_mgmt | 附件三-产权证明文件（示例版）.md | 0 |
| 175 | contract_mgmt | 附件二-租赁物平面图（示例版）.md | 0 |
| 176 | contract_mgmt | 附件一-租赁物进退场签认单（制式版）.md | 0 |
| 177 | contract_mgmt | 附件二-租赁物台班确认单（制式版）.md | 0 |
| 178 | contract_mgmt | 附件一-租赁物进退场签认单（示例版）.md | 0 |
| 179 | contract_mgmt | 附件二-租赁物台班确认单（示例版）.md | 0 |
| 180 | contract_mgmt | 附表一-租赁物丢失损坏赔偿标准（示例版）.md | 0 |
| 181 | contract_mgmt | 附表二-租赁物维修标准（示例版）.md | 0 |
| 182 | contract_mgmt | 附件一-物业服务标准及质量要求（制式版）.md | 0 |
| 183 | contract_mgmt | 附件三-服务质量考核评分表（制式版）.md | 0 |
| 184 | contract_mgmt | 附件二-食堂餐饮服务细则（制式版）.md | 0 |
| 185 | contract_mgmt | 附件四-安全及保险要求（制式版）.md | 0 |
| 186 | contract_mgmt | 附件一-物业服务标准及质量要求（示例版）.md | 0 |
| 187 | contract_mgmt | 附件三-服务质量考核评分表（示例版）.md | 0 |
| 188 | contract_mgmt | 附件二-食堂餐饮服务细则（示例版）.md | 0 |
| 189 | contract_mgmt | 附件四-安全及保险要求（示例版）.md | 0 |
| 190 | contract_mgmt | 附件二-技术需求说明书（示例版）.md | 0 |
| 191 | contract_mgmt | 附件一-保险条款（制式版）.md | 0 |
| 192 | contract_mgmt | 附件三-投保单（制式版）.md | 0 |
| 193 | contract_mgmt | 附件二-保险单（制式版）.md | 0 |
| 194 | contract_mgmt | 附件四-特别约定事项（制式版）.md | 0 |
| 195 | contract_mgmt | 附件一-保险条款（示例版）.md | 0 |
| 196 | contract_mgmt | 附件三-投保单（示例版）.md | 0 |
| 197 | contract_mgmt | 附件二-保险单（示例版）.md | 0 |
| 198 | contract_mgmt | 附件四-特别约定事项（示例版）.md | 0 |
| 199 | contract_mgmt | 附件一-服务范围与需求说明书（制式版）.md | 0 |
| 200 | contract_mgmt | 附件三-服务进度与付款计划表（制式版）.md | 0 |
| 201 | contract_mgmt | 附件二-项目团队配置表（制式版）.md | 0 |
| 202 | contract_mgmt | 附件五-授权委托书（制式版）.md | 0 |
| 203 | contract_mgmt | 附件四-履约评价表（制式版）.md | 0 |
| 204 | contract_mgmt | 附件一-服务范围与需求说明书（示例版）.md | 0 |
| 205 | contract_mgmt | 附件三-服务进度与付款计划表（示例版）.md | 0 |
| 206 | contract_mgmt | 附件二-项目团队配置表（示例版）.md | 0 |
| 207 | contract_mgmt | 附件五-授权委托书（示例版）.md | 0 |
| 208 | contract_mgmt | 附件四-履约评价表（示例版）.md | 0 |
| 209 | contract_mgmt | 综合采购框架合同（阶段四修改）.md | 0 |
| 210 | contract_mgmt | 附件一-标的物清单（制式版）.md | 0 |
| 211 | contract_mgmt | 附件二-结算单（制式版）.md | 0 |
| 212 | contract_mgmt | 附件四-验收单（制式版）.md | 0 |
| 213 | contract_mgmt | 附件三-任务单（示例版）.md | 0 |
| 214 | contract_mgmt | 附件二-结算单（示例版）.md | 0 |
| 215 | contract_mgmt | 附件四-验收单（示例版）.md | 0 |
| 216 | finance | KPI指标体系.md | 0 |
| 217 | finance | KPI指标说明.md | 0 |
| 218 | finance | 报表模板库.md | 0 |
| 219 | finance | 数据字典.md | 0 |
| 220 | finance | 数据源说明.md | 0 |
| 221 | finance | 术语与定义.md | 0 |
| 222 | finance | 经营分析工作流SOP.md | 0 |
| 223 | finance | 经营管理工作区管理规则-v1.0.md | 0 |
| 224 | finance | 经营逃生舱手册.md | 0 |
| 225 | finance | KPI动态仪表盘.md | 0 |
| 226 | finance | 可视化标准.md | 0 |
| 227 | finance | 异常数据阈值规则.md | 0 |
| 228 | finance | 成本结构分析模型.md | 0 |
| 229 | finance | 战略决策模拟.md | 0 |
| 230 | finance | 数据纠错与清洗规则.md | 0 |
| 231 | finance | 智能报告生成器.md | 0 |
| 232 | finance | 经营健康度模型.md | 0 |
| 233 | finance | 经营异常根因分析.md | 0 |
| 234 | finance | 营收预测模型.md | 0 |
| 235 | finance | 财务分析模型.md | 0 |
| 236 | finance | 预警分级响应机制.md | 0 |
| 237 | finance | 历史报告索引.md | 0 |
| 238 | finance | 异常案例库.md | 0 |
| 239 | finance | 现金流预警案例.md | 0 |
| 240 | finance | 经营分析常见问题.md | 0 |
| 241 | finance | 经营改善案例.md | 0 |
| 242 | finance | 行业对标数据.md | 0 |
| 243 | procurement | 五阶段采购流程SOP.md | 0 |
| 244 | procurement | 供应商分级体系.md | 0 |
| 245 | procurement | 供应商报价行为库.md | 0 |
| 246 | procurement | 供应商能力画像模板.md | 0 |
| 247 | procurement | 公司资质与许可清单.md | 0 |
| 248 | procurement | 历史采购价格索引.md | 0 |
| 249 | procurement | 原材料价格指数API配置.md | 0 |
| 250 | procurement | 参数逻辑校验库.md | 0 |
| 251 | procurement | 各类型采购需求要素清单.md | 0 |
| 252 | procurement | 国产替代品牌库.md | 0 |
| 253 | procurement | 成本构成模板库.md | 0 |
| 254 | procurement | 招标信息源清单.md | 0 |
| 255 | procurement | 整改跟踪记录.md | 0 |
| 256 | procurement | 术语与定义.md | 0 |
| 257 | procurement | 联合体伙伴库.md | 0 |
| 258 | procurement | 采购品类编码.md | 0 |
| 259 | procurement | 采购管理工作区管理规则-v2.0.md | 0 |
| 260 | procurement | 采购逃生舱手册.md | 0 |
| 261 | procurement | 采购需求完整性检查清单.md | 0 |
| 262 | procurement | 采购需求审查引擎v2.0.md | 0 |
| 263 | procurement | 采购需求审查引擎v3.0.md | 0 |
| 264 | procurement | 采购需求审查能力增强方案.md | 0 |
| 265 | procurement | 采购需求审核清单v3.0.md | 0 |
| 266 | procurement | 采购需求提报与AI预审工作流.md | 0 |
| 267 | procurement | 采购需求表差距分析与改造建议.md | 0 |
| 268 | procurement | 五大采购方式完整对比.md | 0 |
| 269 | procurement | 价格异常波动预警规则.md | 0 |
| 270 | procurement | 供应商绩效考核细则.md | 0 |
| 271 | procurement | 供应商能力评估矩阵.md | 0 |
| 272 | procurement | 供应商评价标准.md | 0 |
| 273 | procurement | 供应商评估标准.md | 0 |
| 274 | procurement | 动态比价权重模型.md | 0 |
| 275 | procurement | 参数冲突解决方案库.md | 0 |
| 276 | procurement | 地区特殊资质要求库.md | 0 |
| 277 | procurement | 市场行情数据源.md | 0 |
| 278 | procurement | 废标无效响应模式库.md | 0 |
| 279 | procurement | 投标人资质要求对照表.md | 0 |
| 280 | procurement | 控制价计算模型.md | 0 |
| 281 | procurement | 智能供应商推荐引擎.md | 0 |
| 282 | procurement | 比价标准.md | 0 |
| 283 | procurement | 直接采购唯一性论证模板.md | 0 |
| 284 | procurement | 知识库与制度法规一致性检查报告.md | 0 |
| 285 | procurement | 紧急采购条款模板.md | 0 |
| 286 | procurement | 评分标准模板库.md | 0 |
| 287 | procurement | 评分标准解析模板.md | 0 |
| 288 | procurement | 评审专家抽取与回避规则.md | 0 |
| 289 | procurement | 资质关联推理库.md | 0 |
| 290 | procurement | 资质标准库.md | 0 |
| 291 | procurement | 邀请招标供应商核查清单.md | 0 |
| 292 | procurement | 采购台账字段规范.md | 0 |
| 293 | procurement | 采购合同风险条款库.md | 0 |
| 294 | procurement | 采购合同风险矩阵.md | 0 |
| 295 | procurement | 采购合规审查引擎.md | 0 |
| 296 | procurement | 采购合规审查清单.md | 0 |
| 297 | procurement | 采购商机监控配置.md | 0 |
| 298 | procurement | 采购文件模板索引.md | 0 |
| 299 | procurement | 采购方式决策树.md | 0 |
| 300 | procurement | 采购管理制度精要.md | 0 |
| 301 | procurement | 采购谈判策略库.md | 0 |
| 302 | procurement | 采购趋势预测模型.md | 0 |
| 303 | procurement | 采购风险预警体系.md | 0 |
| 304 | procurement | 金额阈值与审批路径.md | 0 |
| 305 | procurement | 非招标方式采购规则.md | 0 |
| 306 | procurement | 价格谈判策略库.md | 0 |
| 307 | procurement | 供应商档案管理流程.md | 0 |
| 308 | procurement | 供应商知识图谱数据模型.md | 0 |
| 309 | procurement | 供应商风险事件库.md | 0 |
| 310 | procurement | 市场调研流程.md | 0 |
| 311 | procurement | 比价案例库.md | 0 |
| 312 | procurement | 用户偏好记忆库.md | 0 |
| 313 | procurement | 知识库变更日志.md | 0 |
| 314 | procurement | 行业对标基准库.md | 0 |
| 315 | procurement | 资质争议处理库.md | 0 |
| 316 | procurement | 采购合规审查流程.md | 0 |
| 317 | procurement | 采购失败案例库.md | 0 |
| 318 | procurement | 采购常见问题与对策.md | 0 |
| 319 | procurement | 采购文件常见错误库.md | 0 |
| 320 | procurement | 采购文件编制流程.md | 0 |
| 321 | procurement | 采购谈判案例库.md | 0 |
| 322 | procurement | 采购降本案例库.md | 0 |
| 323 | procurement | 采购需求审查案例库.md | 0 |
| 324 | procurement | 采购需求审查流程.md | 0 |
| 325 | procurement | 公开招标采购需求表模板.md | 0 |
| 326 | procurement | 评审报告标准模板.md | 0 |
| 327 | procurement | 谈判文件标准结构.md | 0 |
| 328 | procurement | 公司_采购评审专家和评审专家库管理规定.md | 0 |
| 329 | procurement | 雄安北排公司_招标采购管理规定.md | 0 |
| 330 | procurement | 雄安北排公司_采购管理办法.md | 0 |
| 331 | procurement | 雄安北排公司_非招标方式采购管理规定.md | 0 |
| 332 | procurement | 法规索引.md | 0 |
| 333 | procurement | 采购合规红线手册.md | 0 |
| 334 | procurement | 供应商年度评价分数汇总表.md | 0 |
| 335 | procurement | 中华人民共和国招标投标法实施条例.md | 0 |
| 336 | procurement | 河北省实施《中华人民共和国招标投标法》办法.md | 0 |
| 337 | procurement | 采购需求变更函.md | 0 |
| 338 | procurement | 采购价格基准库.md | 1 |
| 339 | bidding | 围标检测规则与案例.md | 1 |
| 340 | bidding | 资质证书管理.md | 1 |
| 341 | bidding | 资质证书自动预警系统.md | 1 |
| 342 | bidding | 中华人民共和国招标投标法.md | 1 |
| 343 | contract_mgmt | 雄安京水_合同管理办法-2025.md | 1 |
| 344 | contract_mgmt | 雄安北排_合同管理办法-2025.md | 1 |
| 345 | contract_mgmt | 附件三-任务单（制式版）.md | 1 |
| 346 | contract_mgmt | 附件五-设备验收单（制式版）.md | 1 |
| 347 | contract_mgmt | 附件六-培训计划与售后服务承诺书（制式版）.md | 1 |
| 348 | contract_mgmt | 附件四-安装调试方案（制式版）.md | 1 |
| 349 | contract_mgmt | 附件五-设备验收单（示例版）.md | 1 |
| 350 | contract_mgmt | 附件六-培训计划与售后服务承诺书（示例版）.md | 1 |
| 351 | contract_mgmt | 附件四-安装调试方案（示例版）.md | 1 |
| 352 | contract_mgmt | 附件一-检测项目清单及单价（制式版）.md | 1 |
| 353 | contract_mgmt | 附件三-检测报告模板（制式版）.md | 1 |
| 354 | contract_mgmt | 附件二-检测标准与方法（制式版）.md | 1 |
| 355 | contract_mgmt | 附件五-在线监测设备清单及运维要求（制式版）.md | 1 |
| 356 | contract_mgmt | 附件四-检测报告异议处理流程（制式版）.md | 1 |
| 357 | contract_mgmt | 附件一-检测项目清单及单价（示例版）.md | 1 |
| 358 | contract_mgmt | 附件三-检测报告模板（示例版）.md | 1 |
| 359 | contract_mgmt | 附件二-检测标准与方法（示例版）.md | 1 |
| 360 | contract_mgmt | 附件五-在线监测设备清单及运维要求（示例版）.md | 1 |
| 361 | contract_mgmt | 附件四-检测报告异议处理流程（示例版）.md | 1 |
| 362 | contract_mgmt | 附件二-技术标准与验收规范（制式版）.md | 1 |
| 363 | contract_mgmt | 附件二-技术标准与验收规范（示例版）.md | 1 |
| 364 | contract_mgmt | 附件一-甲方技术规范（制式版）.md | 1 |
| 365 | contract_mgmt | ⑨劳务派遣合同（示例版）.md | 1 |
| 366 | contract_mgmt | ⑩房屋土地租赁合同（示例版）.md | 1 |
| 367 | contract_mgmt | 附表一-租赁物丢失损坏赔偿标准（制式版）.md | 1 |
| 368 | contract_mgmt | 附表二-租赁物维修标准（制式版）.md | 1 |
| 369 | contract_mgmt | 附件二-技术需求说明书（制式版）.md | 1 |
| 370 | contract_mgmt | ⑬技术服务合同（示例版）.md | 1 |
| 371 | contract_mgmt | ⑭保险合同（示例版）.md | 1 |
| 372 | contract_mgmt | 附件三-任务单（制式版）.md | 1 |
| 373 | procurement | 采购需求表.md | 1 |
| 374 | procurement | 围标检测规则与案例.md | 1 |
| 375 | procurement | 采购价格基准库.md | 1 |
| 376 | procurement | 中华人民共和国招标投标法.md | 1 |
| 377 | procurement | 采购需求表.md | 1 |

**建议操作**: 孤岛节点缺乏关联关系，建议增加 cross-reference 或检查是否应归档

## 风险分布
- 🔴 高（Cos>0.95）: 4 对
- 🟡 中（Cos 0.90–0.95）: 0 对
- 🟢 低（Cos 0.85–0.90）: 11 对
- 🏝️ 孤岛节点: 377 个

---
*仅预警，无 ADR | WinClaw v1.5 conflict_forecaster · 哨兵模式*