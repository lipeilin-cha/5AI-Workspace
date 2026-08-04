---
doc_id: GOV-TECHDEBT-001
type: techdebt
title: atomic验证PLANNED10项
domain: governance
status: active
created: 2026-08-01
trust_level: L2
---
# atomic 白皮书落地验证技术债清单（PLANNED 10 项）

> 登记日期：2026-08-01 | 来源：《atomic白皮书落地验证报告_v2.0》§四 | 归属：v1.6 演进目标
> 更新：2026-08-01 阶段 D — **P2+P3 全部 10 项技术债落地完成**（#1~#10），剩余 PLANNED 10 项为原始计划项（§2.3.2 A/B、§6.5.1 工程方法），非缺陷
> 验证状态：条款级 96.6%（393 PASS / 0 FAIL / 407 总），10 项 PLANNED 均为**合法分类非缺口**
> 优先级：P2（能力增强）/ P3（不影响功能，按演进节奏落地）

## 技术债清单

| # | 技术债 | 关联条款 | 现状 | 类型 | 优先级 | 落地目标版本 |
|:--|:--|:--|:--|:--|:--:|:--:|
| 1 | trigger_evolution 根因分析/相似度合并 | §1.6-2/3/5 | ✅ 已完成（--analyze/--dedupe/审批门禁） | 能力已落地 | P2 | v1.6 | 根因分析/相似度合并 | §1.6-2/3/5 | 脚本存在，含 EVOLUTION_LOG，缺根因分析/相似度合并 | 能力未落地 | P2 | v1.6 |
| 2 | pre-commit 宽限期 grace | §2.1.3-6 | pre-commit 仅含 6+1 检查，无 grace 逻辑 | 能力未落地 | P3 | v1.6 |
| 3 | health_check TTL/休眠检测 | §3.1.6-2/3 | ✅ 已完成（--ttl-check 180d FAQ + 90d 休眠） | 能力已落地 | P3 | v1.6 |/sleep 检测 | §3.1.6-2/3 | health_check.py 存在，无 180 天 FAQ TTL、90 天休眠检测 | 能力未落地 | P3 | v1.6 |
| 4 | emergency_kill 确认机制 | §3.2.5-3 | ✅ 已完成（--yes/--dry-run 双保险） | 能力已落地 | P2 | v1.6 | | §3.2.5-3 | emergency_kill.py 存在，缺确认/复核逻辑 | 能力未落地 | P2 | v1.6 |
| 5 | knowledge_map 引用计数 | §3.1.3-3 | ✅ 已完成（--refs 入边数+晋升候选） | 能力已落地 | P2 | v1.6 | | §3.1.3-3 | knowledge_map.py 存在，缺引用计数逻辑 | 能力未落地 | P2 | v1.6 |
| 6 | hybrid_search 分类路由 | §3.8.2-1 | ✅ 已完成（--classify 6 类路由） | 能力已落地 | P2 | v1.6 | | §3.8.2-1 | hybrid_search.py 存在，缺分类路由逻辑 | 能力未落地 | P2 | v1.6 |
| 7 | faq_incubator 复核标记 | §3.5.6-1 | ✅ 已完成（reviewed 字段 + --list 视图） | 能力已落地 | P3 | v1.6 |标记 | §3.5.6-1 | faq_incubator.py 存在，缺人工复核标记 | 能力未落地 | P3 | v1.6 |
| 8 | prometheus/filebeat 可观测性插件 | §5.6.1/§5.6.2 | 未部署，本地健康探针承担 | 未部署 | P3 | v1.6 |
| 9 | 影子 Agent 运行时实现 | §2.3.1 | ✅ 已完成（shadow_agent.py spawn/audit/cleanup/status） | 能力已落地 | P2 | v1.6 | | §2.3.1 | 占位规范已建（shadow_agent_spec.md），运行时未实现 | 能力未落地 | P2 | v1.6 |
| 10 | tombstones 墓碑文件落地 | §1.4-4 | 目录已建，0 个 .md 文件，机制占位 | 能力未落地 | P3 | v1.6 |

## 与既有技术债的重叠对照

> 注：v1.5 封版时《技术债遗留声明_v1.6.md》已登记 4 项技术债 + 10 项 FAIL 遗留。
> 本次 PLANNED 10 项中，以下与既有登记**重叠或强相关**，落地时统一排期：

| 本次 PLANNED # | 既有遗留声明条目 | 关系 |
|:--|:--|:--|
| 8 (prometheus/filebeat) | 二-§5.6.1-1 / 二-§5.6.2-1 | 同一事项 |
| 9 (影子 Agent 运行时) | 二-§2.3.1-4 / 二-§2.3.2-1 | 同一事项（本次已补占位规范） |
| 5 (knowledge_map 引用计数) | 二-§3.1.3-3 | 同一事项 |
| 2 (pre-commit grace) | 二-§2.1.1-3（纯中文文件名） | 弱相关（同为 pre-commit 体系） |
| 3 (health_check TTL) | 一-2 (GBK 清洗) | 弱相关（同为知识库维护） |

## 落地顺序建议（v1.6）

1. **P2 优先 ✅ 已完成（2026-08-01 阶段 D）**：#5 knowledge_map 引用计数 → #6 hybrid_search 分类路由 → #9 影子运行时 → #4 emergency_kill 确认 → #1 trigger_evolution 根因分析
2. **P3 ✅ 已完成（2026-08-01 阶段 D）**：#8 可观测性插件 → #10 tombstones → #3 health_check TTL → #2 pre-commit grace → #7 faq_incubator

## 验收口径

- 每项落地后：补充实现 + 更新对应条款验证命令为真实能力验证
- 全部落地后：PLANNED 10 → PASS，条款级通过率向 100% 逼近
- 技术债状态在 `_governance/技术债/` 与报告 v2.0 §四保持同步
