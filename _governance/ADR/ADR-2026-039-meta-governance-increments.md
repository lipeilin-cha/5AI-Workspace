---
doc_id: ADR-017
id: ADR-2026-039-meta-governance-increments
type: adr
domain: governance
status: accepted
title: "元治理增量（四法则落地，不建卷八宪法）"
date: 2026-08-02
author: 李培林（老板指令）
decision: "拒绝整卷采纳外部建议的『卷八：元治理宪法』，仅吸收其中 4 条真实盲区（时钟防篡改/紧急通道疲劳防护/PIR 复盘/白皮书衰老预警），以 ADR + 增量脚本方式落地"
alternatives:
  - "整卷采纳（否决：trust_level 层级错标、环境不匹配、逻辑瑕疵、未经审批空降）"
  - "不落地（否决：时钟/紧急通道/复盘/衰老预警确有真实盲区）"
  - "落地为独立 META_CONSTITUTION.md（否决：与 Constitution.md 双轨冲突，且自身未经审批）"
consequences: "health_check.py 新增 --meta-check（NTP 偏差 + 白皮书复审期检查）；新增 breakglass_score.py（紧急通道计分板）；PIR 并入现有 .learnings 体系；不修改 adr_gate.py（避免再次硬编码引发 P0 风险）"
trust_level: L2
tags:
- adr
- governance
- meta-governance
created: '2026-08-02'
---

# ADR-2026-039：元治理增量（四法则落地，不建卷八宪法）

## 背景

2026-08-02 收到外部建议《卷八：🧬 元治理——数字文明自我存续宪法》，提出 10 条元法则。经逐条核验，发现该建议存在以下问题：

1. **治理层级冲突**：自称 P0 元规则覆盖卷二至卷七，但自身未经任何审批流程空降，违反 Constitution.md 第五条（修改宪法必须人工审批）
2. **信任等级语义冲突**：自标 `trust_level: L1`，但现有体系 L1 = `_staging` 草稿区，L4 才是 `_governance` 最高层
3. **技术环境不匹配**：多处引用 `/usr/local/bin/`、Docker、GitHub Actions/GitLab CI、PGP 公钥——本机为 Windows 个人工作区，无 Docker/CI/PGP 体系
4. **逻辑瑕疵**：10 条中 6 条要求"每日巡检报 WARN/降级"，全部部署后将制造它想防的告警疲劳；"区块链式哈希链"做时间锚点属过度设计

但其中 4 条确为真实盲区，值得以贴合现有体系的方式吸收。

## 考虑的方案

| 方案 | 优点 | 缺点 | 风险 |
|------|------|------|------|
| 整卷采纳 | 一次性解决"元认知" | 层级冲突、环境不匹配、死条文 | 高 |
| 独立 META_CONSTITUTION.md | 内容集中 | 与 Constitution.md 双轨冲突 | 高 |
| ADR + 增量脚本（采纳） | 贴合现有体系、可验证、可回滚 | 需要人工确认 | 低 |

## 决策

**拒绝整卷采纳，仅吸收 4 条真实盲区**，以 ADR + 增量脚本方式落地：

| 原法则 | 吸收内容 | 落地方式 |
|:---|:---|:---|
| ② 时钟防篡改锚点 | NTP 偏差检测（>5s 触发 L2 告警） | health_check.py 新增 `--meta-check` |
| ③ 紧急通道疲劳防护 | Break-glass 计分板（初始 100 分，每次 -10，1h 内 ≥3 次冻结 24h） | 新建 tools/breakglass_score.py |
| ⑨ PIR 事后复盘 | L2+ 自愈事件 24h 内生成 PIR | 并入现有 `.learnings/` 体系（不新建 `_governance/PIR/`） |
| ⑩ 白皮书衰老预警 | 90 天复审期检查 + 逾期 180 天治理冻结提示 | health_check.py `--meta-check` |

**明确不做**：
- ❌ 不创建 `_governance/META_CONSTITUTION.md`（避免双轨宪法冲突）
- ❌ 不修改 `adr_gate.py` 硬编码逻辑（2026-07-31 刚因硬编码引发 P0 事故，ADR-2026-032 已定铁律：改配置/核心脚本前必查 schema、五步铁律不可跳）
- ❌ 不引入 Docker/CI/PGP 等环境不支持的条款

## 后果

### 正面影响
- 时钟防篡改：密钥/证书/TTL 依赖的系统时间有了外部锚点校验
- 紧急通道疲劳防护：`--break-glass` 从"最后手段"退化为"日常习惯"的风险得到量化监控
- PIR 复盘：L2+ 自愈事件强制 24h 内沉淀根因，防止同类事故周期性复发
- 白皮书衰老预警：v1.6 修订中，90 天复审机制防止治理文件脱离实际

### 负面影响
- NTP 检查需要公网访问（断网环境会误报，需在脚本中容错）
- 计分板数据为本地 SQLite，无跨机同步

### 需要跟进的事项
- [x] 创建本 ADR
- [x] health_check.py 新增 `--meta-check`（NTP 偏差 + 白皮书复审期检查）
- [x] 新建 tools/breakglass_score.py
- [ ] 验证运行（meta-check 输出 + breakglass_score 自检）
- [ ] 审计日志记录
- [ ] 挂入 Cron（每日巡检）

## 相关规则

- Constitution.md（第五条：审批熔断机制）
- ADR-2026-032（P0 网关崩溃根因与铁律）
- ADR-2026-038（防崩溃加固与治理重构）
- AGENTS.md（文档输出规则、操作边界三层规则）

## 批准

- 提案人：WinClaw（主智能体）
- 批准人：李培林（老板）
- 日期：2026-08-02
