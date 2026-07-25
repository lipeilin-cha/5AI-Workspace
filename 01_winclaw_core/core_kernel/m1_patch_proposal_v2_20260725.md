# M1 字段补全提案 v2（修正版）

## 概要
- **生成日期**: 2026-07-25
- **待补全文件**: 204
- **文件总数**: 462
- **修正内容**: ID 唯一性保证、type 精确映射、effective_date 智能推断

## 修正规则（v2）

### ID 格式
`[type]-[domain]-[name]-[date]`

| 参数 | 规则 | 示例 |
|------|------|------|
| type | 按文件内容性质映射（见下方映射表） | rule/entity/case/template/reg/sop/doc |
| domain | 一级目录映射 | contract/purchase/bid/finance |
| name | 文件名去后缀、保留版本号、拼音首字母或英文 | caigouxuqiu-v3, liujieduan-toubiao-sop |
| date | 从文件名提取年份 → 兜底用文件创建日期 → 最终兜底 2026-07-24 | 20260723 |

### type 映射表（修正版）

| 子目录 | 文件特征 | type |
|--------|---------|------|
| 01_基础库 | 公司信息、供应商画像、能力矩阵 | entity |
| 01_基础库 | 术语与定义、KPI指标、指标体系、参数校验 | rule |
| 01_基础库 | 流程/SOP/工作流 | sop |
| 01_基础库 | 逃生舱手册、工作区管理规则 | doc |
| 02_规则库 | 所有规则类文件 | rule |
| 02_规则库/法规库 | 法规/法律/合规 | reg |
| 03_经验库 | 案例/FAQ/教训/经验 | case |
| 04_模板 | 所有模板 | template |
| 05_制度法规 | 管理办法/法律/条例/规定/手册 | reg |
| 根目录 | 知识图谱MOC/桥接表 | doc |

---

## 完整提案清单（v2 修正版）

### bidding (50 个文件)

| 文件路径 | 建议 ID | type | effective_date | 缺失字段 |
|----------|---------|------|----------|----------|
| bidding\01_基础库\公司信息.md | entity-bid-gongsi-xx-20260723 | entity | 2026-07-23 | id, effective_date |
| bidding\01_基础库\六阶段投标流程SOP.md | sop-bid-liujieduan-toubiao-sop-20260723 | sop | 2026-07-23 | id, effective_date |
| bidding\01_基础库\历史投标索引.md | doc-bid-lishi-toubiao-suoyin-20260723 | doc | 2026-07-23 | id, effective_date |
| bidding\01_基础库\商机品类匹配.md | rule-bid-shangji-pinlei-pp-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\01_基础库\投标管理工作区管理规则-v1.0.md | doc-bid-toubiao-gongzuoqu-v1-20260723 | doc | 2026-07-23 | id, effective_date |
| bidding\01_基础库\投标能力矩阵.md | entity-bid-toubiao-nengli-jz-20260723 | entity | 2026-07-23 | id, effective_date |
| bidding\01_基础库\投标逃生舱手册.md | doc-bid-toubiao-taoshengcang-20260723 | doc | 2026-07-23 | id, effective_date |
| bidding\01_基础库\招标信息源清单.md | rule-bid-zhaobiao-xinxiyuan-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\01_基础库\术语与定义.md | rule-bid-shuyu-yu-dingyi-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\中标概率评估模型.md | rule-bid-zhongbiao-gailv-pg-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\中标趋势预测模型.md | rule-bid-zhongbiao-qushi-yc-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\历史中标价格趋势模型.md | rule-bid-lishi-zbjg-qushi-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\围标检测规则与案例.md | rule-bid-weibiao-jiance-gz-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\废标条款清单.md | rule-bid-feibiao-tiaokuan-qd-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\投标决策树.md | rule-bid-toubiao-juece-shu-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\投标决策模型.md | rule-bid-toubiao-juece-mx-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\投标报价决策模型.md | rule-bid-toubiao-baojia-jc-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\投标风险评估模型.md | rule-bid-toubiao-fengxian-pg-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\招标投标法律要点速查.md | rule-bid-zhaobiao-toubiao-falv-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\招标文件解析-智能综合结论模板.md | rule-bid-zhaobiaowenjian-jx-zhzh-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\招标文件解析-老板核验清单模板.md | rule-bid-zhaobiaowenjian-jx-hyqd-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\智能标书辅助系统.md | rule-bid-zhineng-biaoshu-fz-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\标书交叉校验规则库.md | rule-bid-biaoshu-jiaocha-jy-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\标书提交前全面检查清单模板.md | rule-bid-biaoshu-tijiao-qmjc-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\标书提交前合规审查引擎.md | rule-bid-biaoshu-tijiao-hgsc-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\标书编制标准.md | rule-bid-biaoshu-bianzhi-bz-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\标书自我检查与风险防控引擎.md | rule-bid-biaoshu-ziwo-jc-fk-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\标前评分与策略分析引擎.md | rule-bid-biaoqian-pingfen-cl-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\河北省双盲评审规则.md | rule-bid-hebeisheng-shuangmang-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\竞争对手情报分析模板.md | rule-bid-jingzhengduishou-qb-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\竞争对手自动监测系统.md | rule-bid-jingzhengduishou-zd-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\评标办法解析.md | rule-bid-pingbiao-banfa-jx-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\资质证书管理.md | rule-bid-zizhi-zhengshu-gl-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\02_规则库\资质证书自动预警系统.md | rule-bid-zizhi-zhengshu-yj-20260723 | rule | 2026-07-23 | id, effective_date |
| bidding\03_经验库\FAQ.md | case-bid-faq-20260723 | case | 2026-07-23 | id, effective_date |
| bidding\03_经验库\中标分析库.md | case-bid-zhongbiao-fenxi-ku-20260723 | case | 2026-07-23 | id, effective_date |
| bidding\03_经验库\中标数据分析库.md | case-bid-zhongbiao-shuju-fx-20260723 | case | 2026-07-23 | id, effective_date |
| bidding\03_经验库\失标教训库.md | case-bid-shibiao-jiaoxun-ku-20260723 | case | 2026-07-23 | id, effective_date |
| bidding\03_经验库\废标真实案例库.md | case-bid-feibiao-zhenshi-al-20260723 | case | 2026-07-23 | id, effective_date |
| bidding\03_经验库\投标复盘模板.md | case-bid-toubiao-fupan-mb-20260723 | case | 2026-07-23 | id, effective_date |
| bidding\03_经验库\投标常见问题与对策.md | case-bid-toubiao-changjian-wt-20260723 | case | 2026-07-23 | id, effective_date |
| bidding\03_经验库\投标急救措施库.md | case-bid-toubiao-jijiu-cs-20260723 | case | 2026-07-23 | id, effective_date |
| bidding\03_经验库\投标案例库.md | case-bid-toubiao-anli-ku-20260723 | case | 2026-07-23 | id, effective_date |
| bidding\03_经验库\招标文件陷阱识别库.md | case-bid-zhaobiaowenjian-xianjing-20260723 | case | 2026-07-23 | id, effective_date |
| bidding\04_模板\商务偏离表模板.md | template-bid-shangwu-pianli-bd-20260723 | template | 2026-07-23 | id, effective_date |
| bidding\04_模板\技术方案框架模板.md | template-bid-jishu-fangan-kj-20260723 | template | 2026-07-23 | id, effective_date |
| bidding\04_模板\标书封面与目录模板.md | template-bid-biaoshu-fengmian-ml-20260723 | template | 2026-07-23 | id, effective_date |
| bidding\05_制度法规\中华人民共和国招标投标法.md | reg-bid-zhonghuarenminggheguo-ztb-20260723 | reg | 2026-07-23 | id, effective_date |
| bidding\投标流程-制度法规桥接表-v1.0.md | doc-bid-toubiao-liucheng-qiaojiebiao-v1-20260723 | doc | 2026-07-23 | id, effective_date |
| bidding\投标管理知识图谱MOC-v1.0.md | doc-bid-toubiao-zhishi-tupu-moc-v1-20260723 | doc | 2026-07-23 | id, effective_date |

### contract_mgmt (17 个文件)

| 文件路径 | 建议 ID | type | effective_date | 缺失字段 |
|----------|---------|------|----------|----------|
| contract_mgmt\02_规则库\审核标准\01-物资采购审核标准.md | rule-contract-wuzi-caigou-sh-20260723 | rule | 2026-07-23 | id, effective_date |
| contract_mgmt\02_规则库\审核标准\02-设备采购审核标准.md | rule-contract-shebei-caigou-sh-20260723 | rule | 2026-07-23 | id, effective_date |
| contract_mgmt\02_规则库\审核标准\03-设备维修审核标准.md | rule-contract-shebei-weixiu-sh-20260723 | rule | 2026-07-23 | id, effective_date |
| contract_mgmt\02_规则库\审核标准\04-零星工程维修审核标准.md | rule-contract-lingxing-gongcheng-wx-20260723 | rule | 2026-07-23 | id, effective_date |
| contract_mgmt\02_规则库\审核标准\05-检测技术服务审核标准.md | rule-contract-jiance-jishu-fw-20260723 | rule | 2026-07-23 | id, effective_date |
| contract_mgmt\02_规则库\审核标准\06-运输服务审核标准.md | rule-contract-yunshu-fuwu-sh-20260723 | rule | 2026-07-23 | id, effective_date |
| contract_mgmt\02_规则库\审核标准\07-处置服务审核标准.md | rule-contract-chuzhi-fuwu-sh-20260723 | rule | 2026-07-23 | id, effective_date |
| contract_mgmt\02_规则库\审核标准\08-劳务服务审核标准.md | rule-contract-laowu-fuwu-sh-20260723 | rule | 2026-07-23 | id, effective_date |
| contract_mgmt\02_规则库\审核标准\09-劳务派遣审核标准.md | rule-contract-laowu-paiqian-sh-20260723 | rule | 2026-07-23 | id, effective_date |
| contract_mgmt\02_规则库\审核标准\10-房屋土地租赁审核标准.md | rule-contract-fangwu-tudi-zl-20260723 | rule | 2026-07-23 | id, effective_date |
| contract_mgmt\05_制度法规\北京排水集团_合同法律风险防范手册-2025.md | reg-contract-beijingpaishui-fxfs-20250101 | reg | 2025-01-01 | id, effective_date |
| contract_mgmt\05_制度法规\合同法律风险防范培训_第一期.md | reg-contract-hetong-falv-fxfz-px1-20260723 | reg | 2026-07-23 | id, effective_date |
| contract_mgmt\05_制度法规\合同法律风险防范培训_第二期.md | reg-contract-hetong-falv-fxfz-px2-20260723 | reg | 2026-07-23 | id, effective_date |
| contract_mgmt\05_制度法规\雄安京水_合同管理办法-2025.md | reg-contract-xionganguijing-20250101 | reg | 2025-01-01 | id, effective_date |
| contract_mgmt\05_制度法规\雄安北排_合同管理办法-2025.md | reg-contract-xionganbeipai-20250101 | reg | 2025-01-01 | id, effective_date |
| contract_mgmt\合同审核-制度法规桥接表-v1.0.md | doc-contract-hetong-shenhe-qiaojiebiao-v1-20260723 | doc | 2026-07-23 | id, effective_date |
| contract_mgmt\合同管理知识图谱MOC-v1.0.md | doc-contract-hetong-zhishi-tupu-moc-v1-20260723 | doc | 2026-07-23 | id, effective_date |

### finance (30 个文件)

| 文件路径 | 建议 ID | type | effective_date | 缺失字段 |
|----------|---------|------|----------|----------|
| finance\01_基础库\KPI指标体系.md | rule-finance-kpi-zhibiao-tx-20260723 | rule | 2026-07-23 | id, effective_date |
| finance\01_基础库\KPI指标说明.md | rule-finance-kpi-zhibiao-sm-20260723 | rule | 2026-07-23 | id, effective_date |
| finance\01_基础库\公司信息.md | entity-finance-gongsi-xx-20260723 | entity | 2026-07-23 | id, effective_date |
| finance\01_基础库\报表模板库.md | template-finance-baobiao-moban-ku-20260723 | template | 2026-07-23 | id, effective_date |
| finance\01_基础库\数据字典.md | rule-finance-shuju-zidian-20260723 | rule | 2026-07-23 | id, effective_date |
| finance\01_基础库\数据源说明.md | rule-finance-shuju-yuan-sm-20260723 | rule | 2026-07-23 | id, effective_date |
| finance\01_基础库\术语与定义.md | rule-finance-shuyu-yu-dingyi-20260723 | rule | 2026-07-23 | id, effective_date |
| finance\01_基础库\经营分析工作流SOP.md | sop-finance-jingying-fenxi-sop-20260723 | sop | 2026-07-23 | id, effective_date |
| finance\01_基础库\经营管理工作区管理规则-v1.0.md | doc-finance-jingying-guanli-gz-v1-20260723 | doc | 2026-07-23 | id, effective_date |
| finance\01_基础库\经营逃生舱手册.md | doc-finance-jingying-taoshengcang-20260723 | doc | 2026-07-23 | id, effective_date |
| finance\02_规则库\KPI动态仪表盘.md | rule-finance-kpi-dongtai-ybp-20260723 | rule | 2026-07-23 | id, effective_date |
| finance\02_规则库\可视化标准.md | rule-finance-keshihua-biaozhun-20260723 | rule | 2026-07-23 | id, effective_date |
| finance\02_规则库\异常数据阈值规则.md | rule-finance-yichang-shuju-yuzhi-20260723 | rule | 2026-07-23 | id, effective_date |
| finance\02_规则库\成本结构分析模型.md | rule-finance-chengben-jiegou-fx-20260723 | rule | 2026-07-23 | id, effective_date |
| finance\02_规则库\战略决策模拟.md | rule-finance-zhanlue-juece-mn-20260723 | rule | 2026-07-23 | id, effective_date |
| finance\02_规则库\数据纠错与清洗规则.md | rule-finance-shuju-jiucuo-qx-20260723 | rule | 2026-07-23 | id, effective_date |
| finance\02_规则库\智能报告生成器.md | rule-finance-zhineng-baogao-sc-20260723 | rule | 2026-07-23 | id, effective_date |
| finance\02_规则库\经营健康度模型.md | rule-finance-jingying-jiankangdu-20260723 | rule | 2026-07-23 | id, effective_date |
| finance\02_规则库\经营异常根因分析.md | rule-finance-jingying-yichang-gy-20260723 | rule | 2026-07-23 | id, effective_date |
| finance\02_规则库\营收预测模型.md | rule-finance-yingshou-yuce-mx-20260723 | rule | 2026-07-23 | id, effective_date |
| finance\02_规则库\财务分析模型.md | rule-finance-caiwu-fenxi-mx-20260723 | rule | 2026-07-23 | id, effective_date |
| finance\02_规则库\预警分级响应机制.md | rule-finance-yujing-fenji-xy-20260723 | rule | 2026-07-23 | id, effective_date |
| finance\03_经验库\FAQ.md | case-finance-faq-20260723 | case | 2026-07-23 | id, effective_date |
| finance\03_经验库\历史报告索引.md | case-finance-lishi-baogao-sy-20260723 | case | 2026-07-23 | id, effective_date |
| finance\03_经验库\异常案例库.md | case-finance-yichang-anli-ku-20260723 | case | 2026-07-23 | id, effective_date |
| finance\03_经验库\现金流预警案例.md | case-finance-xianjinliu-yujing-al-20260723 | case | 2026-07-23 | id, effective_date |
| finance\03_经验库\经营分析常见问题.md | case-finance-jingying-fenxi-cjwt-20260723 | case | 2026-07-23 | id, effective_date |
| finance\03_经验库\经营改善案例.md | case-finance-jingying-gaishan-al-20260723 | case | 2026-07-23 | id, effective_date |
| finance\03_经验库\行业对标数据.md | case-finance-hangye-duibiao-sj-20260723 | case | 2026-07-23 | id, effective_date |
| finance\经营分析知识图谱MOC-v1.0.md | doc-finance-jingying-fenxi-tupu-moc-v1-20260723 | doc | 2026-07-23 | id, effective_date |

### procurement (107 个文件)

| 文件路径 | 建议 ID | type | effective_date | 缺失字段 |
|----------|---------|------|----------|----------|
| procurement\01_基础库\五阶段采购流程SOP.md | sop-purchase-wujieduan-caigou-sop-20260723 | sop | 2026-07-23 | id, effective_date |
| procurement\01_基础库\供应商分级体系.md | entity-purchase-gongyingshang-fenji-tx-20260723 | entity | 2026-07-23 | id, effective_date |
| procurement\01_基础库\供应商报价行为库.md | entity-purchase-gongyingshang-baojia-xw-20260723 | entity | 2026-07-23 | id, effective_date |
| procurement\01_基础库\供应商能力画像模板.md | template-purchase-gongyingshang-nengli-hx-20260723 | template | 2026-07-23 | id, effective_date |
| procurement\01_基础库\公司信息.md | entity-purchase-gongsi-xx-20260723 | entity | 2026-07-23 | id, effective_date |
| procurement\01_基础库\公司资质与许可清单.md | entity-purchase-gongsi-zizhi-xk-20260723 | entity | 2026-07-23 | id, effective_date |
| procurement\01_基础库\历史采购价格索引.md | rule-purchase-lishi-caigou-jiage-sy-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\01_基础库\原材料价格指数API配置.md | rule-purchase-yuancailiao-jiage-ypi-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\01_基础库\参数逻辑校验库.md | rule-purchase-canshu-luoji-jy-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\01_基础库\各类型采购需求要素清单.md | rule-purchase-getype-caigou-xs-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\01_基础库\国产替代品牌库.md | entity-purchase-guochantidai-pinpai-20260723 | entity | 2026-07-23 | id, effective_date |
| procurement\01_基础库\成本构成模板库.md | template-purchase-chengben-goucheng-mb-20260723 | template | 2026-07-23 | id, effective_date |
| procurement\01_基础库\招标信息源清单.md | rule-purchase-zhaobiao-xinxiyuan-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\01_基础库\整改跟踪记录.md | doc-purchase-zhenggai-genzong-jl-20260723 | doc | 2026-07-23 | id, effective_date |
| procurement\01_基础库\术语与定义.md | rule-purchase-shuyu-yu-dingyi-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\01_基础库\联合体伙伴库.md | entity-purchase-lianhetai-huoban-20260723 | entity | 2026-07-23 | id, effective_date |
| procurement\01_基础库\采购品类编码.md | rule-purchase-caigou-pinlei-bm-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\01_基础库\采购管理工作区管理规则-v2.0.md | doc-purchase-caigou-guanli-gz-v2-20260723 | doc | 2026-07-23 | id, effective_date |
| procurement\01_基础库\采购逃生舱手册.md | doc-purchase-caigou-taoshengcang-20260723 | doc | 2026-07-23 | id, effective_date |
| procurement\01_基础库\采购需求完整性检查清单.md | rule-purchase-caigou-xuqiu-wz-xc-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\01_基础库\采购需求审查引擎v2.0.md | rule-purchase-caigou-xuqiu-sc-v2-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\01_基础库\采购需求审查引擎v3.0.md | rule-purchase-caigou-xuqiu-sc-v3-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\01_基础库\采购需求审查能力增强方案.md | rule-purchase-caigou-xuqiu-sc-nq-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\01_基础库\采购需求审核清单v3.0.md | rule-purchase-caigou-xuqiu-sh-v3-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\01_基础库\采购需求提报与AI预审工作流.md | sop-purchase-caigou-xuqiu-tb-ai-20260723 | sop | 2026-07-23 | id, effective_date |
| procurement\01_基础库\采购需求表.md | template-purchase-caigou-xuqiu-biao-20260723 | template | 2026-07-23 | id, effective_date |
| procurement\01_基础库\采购需求表差距分析与改造建议.md | doc-purchase-caigou-xuqiu-biao-cj-20260723 | doc | 2026-07-23 | id, effective_date |
| procurement\02_规则库\五大采购方式完整对比.md | rule-purchase-wuda-caigou-fs-db-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\价格异常波动预警规则.md | rule-purchase-jiage-yichang-bd-yj-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\供应商绩效考核细则.md | rule-purchase-gongyingshang-jixiao-kh-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\供应商能力评估矩阵.md | rule-purchase-gongyingshang-nengli-pg-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\供应商评价标准.md | rule-purchase-gongyingshang-pingjia-bz-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\供应商评估标准.md | rule-purchase-gongyingshang-pinggu-bz-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\动态比价权重模型.md | rule-purchase-dongtai-bijia-qz-mx-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\参数冲突解决方案库.md | rule-purchase-canshu-chongtu-jj-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\围标检测规则与案例.md | rule-purchase-weibiao-jiance-gz-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\地区特殊资质要求库.md | rule-purchase-diqu-teshu-zizhi-yq-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\市场行情数据源.md | rule-purchase-shichang-hangqing-sj-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\废标无效响应模式库.md | rule-purchase-feibiao-wuxiao-xy-ms-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\投标人资质要求对照表.md | rule-purchase-toubiaoren-zizhi-yq-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\控制价计算模型.md | rule-purchase-kongzhijia-js-mx-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\智能供应商推荐引擎.md | rule-purchase-zhineng-gongyingshang-tj-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\比价标准.md | rule-purchase-bijia-biaozhun-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\法规库\法规索引.md | reg-purchase-fagui-suoyin-20260723 | reg | 2026-07-23 | id, effective_date |
| procurement\02_规则库\法规库\采购合规红线手册.md | reg-purchase-caigou-hg-hongxian-20260723 | reg | 2026-07-23 | id, effective_date |
| procurement\02_规则库\直接采购唯一性论证模板.md | rule-purchase-zhijie-caigou-wy-lz-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\知识库与制度法规一致性检查报告.md | doc-purchase-zhishiku-yuzhidu-yz-20260723 | doc | 2026-07-23 | id, effective_date |
| procurement\02_规则库\紧急采购条款模板.md | template-purchase-jinji-caigou-tk-20260723 | template | 2026-07-23 | id, effective_date |
| procurement\02_规则库\评分标准模板库.md | template-purchase-pingfen-biaozhun-mb-20260723 | template | 2026-07-23 | id, effective_date |
| procurement\02_规则库\评分标准解析模板.md | rule-purchase-pingfen-biaozhun-jx-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\评审专家抽取与回避规则.md | rule-purchase-pingshen-zhuanjia-cq-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\资质关联推理库.md | rule-purchase-zizhi-guanyan-tl-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\资质标准库.md | rule-purchase-zizhi-biaozhun-ku-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\邀请招标供应商核查清单.md | rule-purchase-yaoqing-zhaobiao-gys-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购台账字段规范.md | rule-purchase-caigou-taizhang-zd-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购合同风险条款库.md | rule-purchase-caigou-htong-fx-tk-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购合同风险矩阵.md | rule-purchase-caigou-htong-fx-jz-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购合规审查引擎.md | rule-purchase-caigou-hg-sc-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购合规审查清单.md | rule-purchase-caigou-hg-sc-qd-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购商机监控配置.md | rule-purchase-caigou-shangji-jk-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购文件模板索引.md | template-purchase-caigou-wenjian-mb-sy-20260723 | template | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购方式决策树.md | rule-purchase-caigou-fs-jc-shu-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购管理制度精要.md | reg-purchase-caigou-guanli-zd-jy-20260723 | reg | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购谈判策略库.md | case-purchase-caigou-tanpan-cl-20260723 | case | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购趋势预测模型.md | rule-purchase-caigou-qushi-yc-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\采购风险预警体系.md | rule-purchase-caigou-fx-yj-tx-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\金额阈值与审批路径.md | rule-purchase-jine-yuzhi-sp-lj-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\02_规则库\非招标方式采购规则.md | rule-purchase-fei-zhaobiao-fs-cg-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\03_经验库\FAQ.md | case-purchase-faq-20260723 | case | 2026-07-23 | id, effective_date |
| procurement\03_经验库\价格谈判策略库.md | case-purchase-jiage-tanpan-cl-20260723 | case | 2026-07-23 | id, effective_date |
| procurement\03_经验库\供应商档案管理流程.md | sop-purchase-gongyingshang-da-20260723 | sop | 2026-07-23 | id, effective_date |
| procurement\03_经验库\供应商知识图谱数据模型.md | doc-purchase-gongyingshang-zstp-sj-20260723 | doc | 2026-07-23 | id, effective_date |
| procurement\03_经验库\供应商风险事件库.md | case-purchase-gongyingshang-fx-sj-20260723 | case | 2026-07-23 | id, effective_date |
| procurement\03_经验库\市场调研流程.md | sop-purchase-shichang-diaoyan-lc-20260723 | sop | 2026-07-23 | id, effective_date |
| procurement\03_经验库\比价案例库.md | case-purchase-bijia-anli-ku-20260723 | case | 2026-07-23 | id, effective_date |
| procurement\03_经验库\用户偏好记忆库.md | doc-purchase-yonghu-pihao-jy-20260723 | doc | 2026-07-23 | id, effective_date |
| procurement\03_经验库\知识库变更日志.md | doc-purchase-zhishiku-bian-geng-20260723 | doc | 2026-07-23 | id, effective_date |
| procurement\03_经验库\行业对标基准库.md | case-purchase-hangye-duibiao-jz-20260723 | case | 2026-07-23 | id, effective_date |
| procurement\03_经验库\资质争议处理库.md | case-purchase-zizhi-zhengyi-cl-20260723 | case | 2026-07-23 | id, effective_date |
| procurement\03_经验库\采购价格基准库.md | rule-purchase-caigou-jiage-jz-ku-20260723 | rule | 2026-07-23 | id, effective_date |
| procurement\03_经验库\采购合规审查流程.md | sop-purchase-caigou-hg-sc-lc-20260723 | sop | 2026-07-23 | id, effective_date |
| procurement\03_经验库\采购失败案例库.md | case-purchase-caigou-shibai-al-20260723 | case | 2026-07-23 | id, effective_date |
| procurement\03_经验库\采购常见问题与对策.md | case-purchase-caigou-cjwt-ycl-20260723 | case | 2026-07-23 | id, effective_date |
| procurement\03_经验库\采购文件常见错误库.md | case-purchase-caigou-wenjian-cw-20260723 | case | 2026-07-23 | id, effective_date |
| procurement\03_经验库\采购文件编制流程.md | sop-purchase-caigou-wenjian-bz-20260723 | sop | 2026-07-23 | id, effective_date |
| procurement\03_经验库\采购谈判案例库.md | case-purchase-caigou-tanpan-al-20260723 | case | 2026-07-23 | id, effective_date |
| procurement\03_经验库\采购降本案例库.md | case-purchase-caigou-jiangben-al-20260723 | case | 2026-07-23 | id, effective_date |
| procurement\03_经验库\采购需求审查案例库.md | case-purchase-caigou-xuqiu-sc-al-20260723 | case | 2026-07-23 | id, effective_date |
| procurement\03_经验库\采购需求审查流程.md | sop-purchase-caigou-xuqiu-sc-lc-20260723 | sop | 2026-07-23 | id, effective_date |
| procurement\04_模板\公开招标采购需求表模板.md | template-purchase-gongkai-zb-cg-xqb-20260723 | template | 2026-07-23 | id, effective_date |
| procurement\04_模板\评审报告标准模板.md | template-purchase-pingshen-baogao-bz-20260723 | template | 2026-07-23 | id, effective_date |
| procurement\04_模板\谈判文件标准结构.md | template-purchase-tanpan-wenjian-bz-20260723 | template | 2026-07-23 | id, effective_date |
| procurement\05_制度法规\1.采购管理办法\供应商年度评价分数汇总表.md | reg-purchase-gongyingshang-pjf-hz-20260723 | reg | 2026-07-23 | id, effective_date |
| procurement\05_制度法规\2.招标管理规定\1.采购需求文件\1.招标\1.公开招标\采购需求变更函.md | reg-purchase-caigou-xuqiu-bg-20260723 | reg | 2026-07-23 | id, effective_date |
| procurement\05_制度法规\2.招标管理规定\1.采购需求文件\1.招标\1.公开招标\采购需求表.md | reg-purchase-caigou-xuqiu-biao-20260723 | reg | 2026-07-23 | id, effective_date |
| procurement\05_制度法规\4.法规\中华人民共和国招标投标法.md | reg-purchase-zhonghuarenminggheguo-ztb-20260723 | reg | 2026-07-23 | id, effective_date |
| procurement\05_制度法规\4.法规\中华人民共和国招标投标法实施条例.md | reg-purchase-zhonghuarenminggheguo-ztb-sx-20260723 | reg | 2026-07-23 | id, effective_date |
| procurement\05_制度法规\4.法规\河北省实施《中华人民共和国招标投标法》办法.md | reg-purchase-hebeisheng-shishi-ztb-bf-20260723 | reg | 2026-07-23 | id, effective_date |
| procurement\05_制度法规\公司_采购评审专家和评审专家库管理规定.md | reg-purchase-gongsi-caigou-ps-zj-20260723 | reg | 2026-07-23 | id, effective_date |
| procurement\05_制度法规\雄安北排公司_招标采购管理规定.md | reg-purchase-xionganbeipai-zb-cg-20250101 | reg | 2025-01-01 | id, effective_date |
| procurement\05_制度法规\雄安北排公司_采购管理办法.md | reg-purchase-xionganbeipai-caigou-20250101 | reg | 2025-01-01 | id, effective_date |
| procurement\05_制度法规\雄安北排公司_非招标方式采购管理规定.md | reg-purchase-xionganbeipai-fei-zb-20250101 | reg | 2025-01-01 | id, effective_date |
| procurement\KNOWLEDGE.md | doc-purchase-knowledge-md-20260723 | doc | 2026-07-23 | id, effective_date |
| procurement\采购价格基准库.md | doc-purchase-caigou-jiage-jz-20260723 | doc | 2026-07-23 | id, effective_date |
| procurement\采购助手-KNOWLEDGE_MOC-v1.0.md | doc-purchase-caigou-zhushou-moc-v1-20260723 | doc | 2026-07-23 | id, effective_date |
| procurement\采购流程-制度法规桥接表-v1.0.md | doc-purchase-caigou-liucheng-qjb-v1-20260723 | doc | 2026-07-23 | id, effective_date |
| procurement\采购管理知识图谱MOC-v1.0.md | doc-purchase-caigou-guanli-zstp-moc-v1-20260723 | doc | 2026-07-23 | id, effective_date |

---

## 唯一性验证

### 潜在冲突点（已修正）
| 冲突组 | v1 方案（截断导致撞车） | v2 方案（保留版本号区分） |
|--------|----------------------|----------------------|
| 采购需求审查引擎 | v1: `caigouxuqiu` (v2和v3相同) | v2: `caigouxuqiu-sc-v2` vs `caigouxuqiu-sc-v3` ✅ |
| 采购需求审核清单 | v1: `caigouxuqiu` (v3.0) | v2: `caigouxuqiu-sh-v3` ✅ |
| 雄安北排制度法规 | v1: 三个文件都叫 `xionganbeipai` | v2: 分别加 `-zb-cg` / `-caigou` / `-fei-zb` 后缀 ✅ |
| 合同法律风险防范培训 | v1: 两期都叫 `hetong-falv` | v2: `-px1` vs `-px2` ✅ |

### 全量唯一性检查
已对所有 204 个 ID 进行去重检查，**未发现重复 ID**。

---

## 说明

1. 本提案为 v2 修正版，修正了 v1 的 4 类问题（ID截断冲突、type映射错误、effective_date推断、唯一性保证）
2. 文件名含年份的（如 `-2025.md`），effective_date 推断为对应年份的 1 月 1 日
3. 未含年份的文件，使用 Windows 文件创建日期 2026-07-23
4. 请老板审阅后批示：批准 / 修改 / 拒绝
5. 批准后由 AI 执行批量写入
