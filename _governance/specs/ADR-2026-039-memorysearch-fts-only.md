---
doc_id: ADR-2026-039
status: accepted
last_updated: 2026-08-04
type: adr
domain: governance
---
# ADR-2026-039: memorySearch 采用 FTS-only 方案，放弃 embedding 向量检索

- **状态**: accepted（2026-08-04，治理层确认）
- **决策者**: 李培林（治理层） + 主智能体
- **关联**: 步骤 3（memory 索引重建）、宪章 5.B.4/5.B.6、事故 2026-08-04（配置还原）

## 背景

OpenClaw/WinClaw 的 memorySearch 支持两种模式：
1. **embedding 向量检索**：需配置 embedding provider（远端 API），语义相似度检索
2. **FTS-only（全文检索）**：provider=none，本地 SQLite FTS 关键词检索

2026-08-03 至 08-04 期间，主智能体尝试为 memorySearch 配置 `provider=none`（FTS-only）以重建 memory 索引，遭遇以下问题：

1. **Doctor/sanitize 在 Gateway 重启时剥离 `agents.defaults.memorySearch` 配置**（实测 2 次确认，配置 27024B→25602B）——即使 OpenClaw dist schema（schema-DRyO1XBt.js，113 处 memorySearch）确认该字段合法
2. 配置剥离触发了 watch_config 守护进程的 golden 还原机制，叠加 7-31 重建时 golden 缺失 5 业务智能体条目的历史缺陷，导致 agents.list 从 12 缩水到 7（P0 级事故，已修复）
3. CLI `openclaw memory index --force/--fix` 均因坚持 openai embedding 探测而中止
4. 网关 `https://winclaw-aigtw.winicssec.com:3001/v1` 无 /v1/embeddings 端点

## 决策

**memorySearch 采用 FTS-only（全文检索）方案，放弃 embedding 向量检索。**

- 不在 openclaw.json 中配置 `agents.defaults.memorySearch`（避免 Doctor 剥离触发配置守卫）
- memory 检索使用 CLI FTS 直查（`openclaw memory search` 或等效命令）
- embedding 向量检索列为 **v2.1 优化项**，单独迭代引入

## 理由

1. **稳定性优先**：Doctor 剥离行为与当前 Gateway 版本存在兼容性问题，硬上配置=反复触发配置守卫=事故重演（2026-08-04 已发生 P0 级事故）
2. **FTS 满足上线需求**：全文检索可覆盖宪章 5.B.4（sync_notes.py 相似度合并）、5.B.6（降级阈值）的元数据 + 关键词场景
3. **宪章无 embedding 强制要求**：未发现任何条款要求向量检索
4. **投入产出比**：搭建 embedding pipeline（模型加载/向量库/维度匹配/索引重建）约 2-4 小时，且易引入新 P0

## 影响

- 语义检索能力缺失（近义词/意图匹配弱于向量检索）→ 标注为 Known Limitation
- memory_search 工具在 gateway 侧可能报 "index metadata is missing"（meta 表 0 行）→ 使用 CLI FTS 替代
- 未来 v2.1 引入 embedding 时需：先确认 Doctor 不剥离 → 升级 Gateway 或规避 sanitize → 分阶段灰度

## 后续

- [ ] DASHBOARD.md 标注 "Memory 全文检索：FTS-only（embedding 向量检索作为 v2.1 优化项）"
- [ ] 评估 CLI FTS 直查替代 memory_search 的可行性并落地（步骤 3 收尾）
- [ ] v2.1 迭代规划 embedding 方案（含 Doctor 剥离规避）
