# ============================================================
# WinClaw 指令：v1.6 白皮书修订启动（最终执行版）
# 依据：ADR-2026-021（已 accepted）
# 目标：将验收总分从 30/75 提升至 60+/75
# 下次验收：2026-08-28
# ============================================================

cd C:\WinClaw_Vault
$ts = Get-Date -Format 'yyyyMMdd_HHmmss'
Write-Host "📜 启动 v1.6 白皮书修订流程..." -ForegroundColor Cyan

# ============================================================
# Phase 1: 规范冻结（2026-07-29 ~ 08-07）
# ============================================================

# --- Step 1: 创建 v1.6 工作区目录结构 ---
Write-Host "`n[Step 1] 创建 v1.6 工作区..." -ForegroundColor Yellow

$dirs = @(
    "_governance\WinClawAI_白皮书-v1.6_修订中",
    "_governance\WinClawAI_白皮书-v1.6_修订中\卷一_治理哲学",
    "_governance\WinClawAI_白皮书-v1.6_修订中\卷二_物理架构",
    "_governance\WinClawAI_白皮书-v1.6_修订中\卷三_知识规范",
    "_governance\WinClawAI_白皮书-v1.6_修订中\卷四_治理运维",
    "_governance\WinClawAI_白皮书-v1.6_修订中\卷五_安全应急",
    "_governance\WinClawAI_白皮书-v1.6_修订中\卷六_演化传承",
    "_governance\WinClawAI_白皮书-v1.6_修订中\卷七_治理工具",
    "_governance\WinClawAI_白皮书-v1.6_修订中\卷八_验收标准",
    "_governance\设计思想溯源",
    "_governance\ADR",
    "_staging\dev_wip"
)

foreach ($dir in $dirs) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
        Write-Host "  ✅ 创建: $dir" -ForegroundColor Green
    } else {
        Write-Host "  ℹ️ 已存在: $dir" -ForegroundColor Gray
    }
}

# --- Step 2: 创建 v1.6 修订总纲 README ---
Write-Host "`n[Step 2] 创建 v1.6 修订总纲..." -ForegroundColor Yellow

$readmeContent = @"
# 白皮书 v1.6 修订总纲

> 启动日期：2026-07-29
> 决策依据：ADR-2026-021（已 accepted）
> 验收目标：2026-08-28，总分 >= 60/75（80%）
> 验收工具：v1.4 验收脚本（自动化自检报告生成）

## 修订哲学

v1.5 回答了"有没有"的问题——治理架构是否建成。
v1.6 要回答"好不好"的问题——治理是否可用、可信、可持续。

## 14 项修订总览

### P0 级（Phase 1：07-29 ~ 08-07，必须冻结）

| # | 条款 | 核心变更 |
|:---:|:---|:---|
| 1 | 卷二 §2.2 | 新增 concepts/ 目录定义 |
| 2 | 卷二 §2.2 | 新增 Historical 别名生命周期管理 |
| 3 | 卷二 §2.2 | 文件名字符集白名单（禁 Emoji） |
| 4 | 卷三 §3.1.2 | status: pending 合法性 + placeholder 豁免 |
| 5 | 卷七 §7.10 | ADM 三字段强制 + placeholder 豁免 |
| 6 | 卷七 §7.x | WIP 管理规范（dev_wip 唯一开发区域） |

### P1 级（Phase 2：08-07 ~ 08-21，应当完成）

| # | 条款 | 核心变更 |
|:---:|:---|:---|
| 7 | 卷三 §3.1.3 | 占位文件转正 SOP（三步法） |
| 8 | 卷三 §3.2 | 文件夹链接必须指向 MOC |
| 9 | 卷一 §1.5 | 人类提交占比 >=80% 量化指标 |
| 10 | 卷七 §7.7 | 术语统一表（已创建草稿） |
| 11 | 卷四 §4.x | 自检报告自动化标准 |

### P2 级（Phase 3：08-21 ~ 08-28，争取完成）

| # | 条款 | 核心变更 |
|:---:|:---|:---|
| 12 | 卷五 §5.4 | L1-L4 五级自愈测试脚本规范 |
| 13 | 卷六 §6.x | Git Tag 强制 + CHANGELOG 对齐 |
| 14 | 卷六 §6.4 | 设计思想溯源文件规范 |

## 验收分数预测

```
2026-07-29 (v1.3 + v1.5):  30/75 (40%)  [基线]
2026-08-07 (Phase 1 完成):  38/75 (51%)  [规范冻结]
2026-08-14 (Phase 2 中期):  45/75 (60%)  [内容建设]
2026-08-21 (Phase 2 完成):  55/75 (73%)  [接近达标]
2026-08-28 (终验目标):       62/75 (83%)  [治理达标]
```

## 治理原则（v1.6 新增）

1. **规范即代码**：每个条款必须有对应的自动化检查
2. **豁免优于例外**：placeholder 有合法身份，比假装不存在更好
3. **溯源优于记忆**：每个决策的"为什么"必须被记录
4. **渐进优于完美**：追求每月进步 10 分，而非一次满分

---
> **签字确认栏**
> | 角色 | 姓名 | 签字 | 日期 |
> |:---|:---|:---|:---|
> | 总架构师 | 李沛霖 | [签名] | 2026-07-29 |
> | 技术负责人 | | | |
> | 运维负责人 | | | |
>
> **本修订自签字之日起生效，作为白皮书 v1.6 修订的唯一依据。**
> **下次验收：2026-08-28 | 目标分数：62/75（83%）**
"@

Set-Content "_governance\WinClawAI_白皮书-v1.6_修订中\README.md" $readmeContent -Encoding UTF8
Write-Host "  ✅ v1.6 修订总纲已创建" -ForegroundColor Green

# --- Step 3: 迁移 ADR-2026-021 至正式位置 ---
Write-Host "`n[Step 3] 迁移 ADR-2026-021 至正式位置..." -ForegroundColor Yellow

$adrContent = @"
---
id: ADR-2026-021
type: adr
domain: governance
status: accepted
title: 白皮书 v1.6 修订决策记录
date: 2026-07-29
supersedes: ADR-2026-018 (白皮书 v1.5 基线)
---

# ADR-2026-021：白皮书 v1.6 修订

## 背景

2026-07-29 的 v1.3 全量验收发现：
- 总分 30/75（40%），前置门槛 6/6 通过
- 剩余 1 项 FAIL（3.2 文件夹链接，30 条，已归档为技术债）
- 34 项 WARN、7 项 INFO，均为"规范遗漏"或"功能待建设"

验收过程本身暴露了脚本精度问题（PowerShell 5.1 BOM、数组语义、编码解析），
这些问题已在验收工具迭代中修复（共 13 次提交），但揭示了白皮书规范层面的漏洞。

## 决策

发起白皮书 v1.6 修订，分三阶段推进：
- Phase 1 (07-29~08-07): 规范冻结，ADR 全部 accepted
- Phase 2 (08-07~08-21): 内容建设，占位转正，脚本补全
- Phase 3 (08-21~08-28): 验收冲刺，终验达标

## 修订范围（14 项）

### P0（必须完成 - Phase 1）
1. 卷二 §2.2: concepts/ 目录定义 + Historical 别名生命周期
2. 卷二 §2.2: 文件名禁止 Emoji（已实践验证）
3. 卷三 §3.1.2: status: pending 合法性 + placeholder 豁免
4. 卷七 §7.10: ADM 三字段强制 + placeholder 豁免
5. 卷七 §7.x: WIP 管理规范（_staging/dev_wip/ 唯一开发区域）
6. 卷七 §7.x: .gitignore 强制覆盖规则

### P1（应当完成 - Phase 2）
7. 卷三 §3.1.3: 占位文件转正 SOP（三步法）
8. 卷三 §3.2: 文件夹链接处理规则
9. 卷一 §1.5: 人类提交占比 >=80% 量化指标
10. 卷七 §7.7: 术语统一表
11. 卷四 §4.x: 自检报告自动化标准

### P2（争取完成 - Phase 3）
12. 卷五 §5.4: L1-L4 五级自愈测试脚本规范
13. 卷六 §6.x: Git Tag 强制 + CHANGELOG 对齐
14. 卷六 §6.4: 设计思想溯源文件规范

## 影响

### 对知识体系的影响
- 所有新增/修改的条款，必须在 _approved/ 下对应的 MOC 中体现
- 占位文件转正 SOP 将直接影响当前 457 个孤立节点的处置方式

### 对验收体系的影响
- v1.4 验收脚本必须同步更新检查逻辑
- 下次验收（2026-08-28）将使用 v1.4 验收脚本 + v1.6 白皮书

### 对开发流程的影响
- _staging/dev_wip/ 成为唯一合法的"在制品"存放区
- 所有合同模板的开发必须在 dev_wip 中完成，转正时通过 ADR 审批进入 _approved/

## 验证标准

2026-08-28 验收时，以下指标必须达成：
- 总分 >= 60/75（80%）
- 前置门槛 6/6 保持通过
- FAIL 项 = 0
- WARN 项 <= 10

## 关联文件

- 验收报告：`_metrics\reports\acceptance_report_20260728.md`
- 技术债清单：`_metrics\reports\technical_debt_register_*.md`
- MOC 审计：`_metrics\reports\moc_audit_*.md`
- 链接验证：`_metrics\reports\link_validation_*.md`
- 索引重建：`_metrics\reports\index_rebuild_*.md`
- 修订总纲：`_governance\WinClawAI_白皮书-v1.6_修订中\README.md`

## 修订节奏

| 阶段 | 时间 | 产出 |
|:---:|:---|:---|
| Phase 1 | 2026-07-29 ~ 08-07 | ADR 全部 accepted，条款文本定稿 |
| Phase 2 | 2026-08-07 ~ 08-21 | 占位文件转正、脚本补全、术语表建立 |
| Phase 3 | 2026-08-21 ~ 08-28 | 全量自检、修复、文档归档 |
| 终验 | 2026-08-28 | v1.4 验收脚本 + v1.6 白皮书终验 |
"@

Set-Content "_governance\ADR\ADR-2026-021-whitepaper-v1.6-revision.md" $adrContent -Encoding UTF8
Write-Host "  ✅ ADR-2026-021 已迁入 _governance\ADR\" -ForegroundColor Green

# --- Step 4: 创建术语统一表（正式版）---
Write-Host "`n[Step 4] 确认术语统一表..." -ForegroundColor Yellow

$glossaryContent = @"
# 术语统一表

> 状态：Draft（2026-07-29）
> 关联 ADR：ADR-2026-021（卷七 §7.7）
> 目标版本：v1.6
> 用途：消除知识库中的"同义多词"现象

## 治理相关

| 推荐术语 | 禁止使用 | 说明 |
|:---|:---|:---|
| 白皮书（Whitepaper） | 规范文档、治理手册 | 统一使用"白皮书" |
| ADR | 决策记录、架构笔记 | 格式：ADR-YYYY-NN |
| MOC（Map of Content） | 知识地图、导航页 | Obsidian 原生概念 |
| 占位文件（Placeholder） | 空文件、骨架文件 | type: placeholder |
| 转正（Promotion） | 激活、发布 | placeholder → active |
| 一票否决（Veto） | 阻断项 | 前置门槛 FAIL |
| 技术债（Technical Debt） | 遗留问题 | 已登记在 debt register |

## 技术相关

| 推荐术语 | 禁止使用 | 说明 |
|:---|:---|:---|
| 验收脚本（Acceptance Script） | 检查工具 | PowerShell 脚本 |
| 前置门槛（Prerequisite） | 前置条件 | P.1 ~ P.6 |
| Frontmatter | YAML 头、元数据 | 文件顶部 --- 区域 |
| 索引（Index） | 目录树 | cross_index/index.json |
| WikiLink | 双链、方括号链接 | [[链接目标]] |
| 断链（Broken Link） | 死链 | 指向不存在目标 |

## 状态相关

| 推荐术语 | 禁止使用 | 说明 |
|:---|:---|:---|
| active | 生效、启用 | status: active |
| pending | 待定、挂起 | status: pending |
| deprecated | 废弃、过时 | status: deprecated |
| draft | 草稿、初稿 | status: draft |

## 治理原则

1. 术语一致性 > 表达灵活性
2. 首次出现用全称，后续可用缩写
3. 禁止中英文混搭造词
4. 白皮书定义优先于本表
5. 修改本表需通过 ADR 审批
"@

Set-Content "_governance\术语统一表.md" $glossaryContent -Encoding UTF8
Write-Host "  ✅ 术语统一表已创建（正式位置）" -ForegroundColor Green

# --- Step 5: 创建设计思想溯源框架 ---
Write-Host "`n[Step 5] 创建设计思想溯源框架..." -ForegroundColor Yellow

$originReadme = @"
# 设计思想溯源

> 本目录存放 WinClaw 治理体系中每个重大架构决策的"为什么"。
> 每条溯源文件解释一个设计选择的历史背景、替代方案和最终决策理由。
> 这是白皮书 v1.6 新增的"治理考古学"层。

## 溯源文件格式

---
id: origin-{编号}
type: origin
domain: governance
title: "{决策主题}的设计溯源"
date: YYYY-MM-DD
related_adr: ADR-XXXX-XX
---

# {决策主题}的设计溯源

## 背景与痛点
{当时遇到了什么问题？}

## 候选方案
- 方案 A: {描述} → 优缺点
- 方案 B: {描述} → 优缺点

## 最终决策
{选择了哪个方案，为什么？}

## 后续演化
{这个决策后来如何演化？}

## 已记录的溯源

（暂无——v1.6 Phase 2 开始填充）
"@

Set-Content "_governance\设计思想溯源\README.md" $originReadme -Encoding UTF8
Write-Host "  ✅ 设计思想溯源框架已创建" -ForegroundColor Green

# --- Step 6: 创建各卷修订追踪文件 ---
Write-Host "`n[Step 6] 创建各卷修订追踪文件..." -ForegroundColor Yellow

$trackers = @{
    "卷一_治理哲学" = @"
# 卷一 修订追踪（v1.6）

## P1 任务
- [ ] §1.5 人机共治：增补"人类提交占比 >=80%"量化指标
  - 验收检查项：7.1（已 PASS）
  - 新增检查：统计 git log 中人类提交 vs 自动化提交比例
  - 截止：2026-08-14
"@
    "卷二_物理架构" = @"
# 卷二 修订追踪（v1.6）

## P0 任务
- [ ] §2.2 目录规范：增补 concepts/ 定义
- [ ] §2.2 目录规范：增补 Historical 别名生命周期
- [ ] §2.2 文件名规范：禁止 Emoji + 字符集白名单
  - 截止：2026-08-07

## 参考
- 草案：v1.6_drafts\卷二_目录规范增补.md
"@
    "卷三_知识规范" = @"
# 卷三 修订追踪（v1.6）

## P0 任务
- [ ] §3.1.2 Frontmatter：增补 status: pending 合法性
- [ ] §3.1.2 Frontmatter：增补 placeholder 豁免条款
  - 截止：2026-08-07

## P1 任务
- [ ] §3.1.3 知识流转：占位文件转正 SOP（三步法）
- [ ] §3.2 链接规范：文件夹链接必须指向 MOC
  - 截止：2026-08-14

## 参考
- 草案：v1.6_drafts\卷三_Frontmatter与知识流转增补.md
"@
    "卷四_治理运维" = @"
# 卷四 修订追踪（v1.6）

## P1 任务
- [ ] §4.x 自检报告自动化：每次验收前自动生成
- [ ] §4.x ADR 数量目标：>=22 条（当前 12 条）
  - 截止：2026-08-14
"@
    "卷五_安全应急" = @"
# 卷五 修订追踪（v1.6）

## P1 任务
- [ ] §5.4 应急决策树：L1-L4 五级自愈测试脚本规范
- [ ] §5.x 安全配置基线：cost_guard.py + 熔断 + 限流
  - 截止：2026-08-21

## P2 任务
- [ ] §5.6 高危操作冷静期配置
- [ ] §5.7 网络隔离（127.0.0.1 绑定）
- [ ] §5.11 Trace ID 日志结构
"@
    "卷六_演化传承" = @"
# 卷六 修订追踪（v1.6）

## P2 任务
- [ ] §6.x 版本沿革：CHANGELOG 与 Git Tag 强制对齐
- [ ] §6.4 设计思想溯源：每个重大决策必须附带溯源文件
  - 截止：2026-08-21

## 新增目录
- _governance\设计思想溯源\（存放每个重大决策的"为什么"文档）
"@
    "卷七_治理工具" = @"
# 卷七 修订追踪（v1.6）

## P0 任务
- [ ] §7.10 ADM 规范：id/type/domain 三字段强制 + placeholder 豁免
- [ ] §7.x Git 工作流：_staging/dev_wip/ 唯一开发区域
- [ ] §7.x .gitignore 强制覆盖规则
  - 截止：2026-08-07

## P1 任务
- [ ] §7.7 术语统一表：已创建，需持续维护
- [ ] §7.x 验收脚本 v1.4 升级
  - 自动生成自检报告
  - 新增 placeholder 豁免逻辑
  - 新增目录链接检测算法
  - 截止：2026-08-14

## 参考
- 草案：v1.6_drafts\v1.4_验收脚本升级草案.md
"@
    "卷八_验收标准" = @"
# 卷八 修订追踪（v1.6）

## 验收脚本升级：v1.3 → v1.4

### 自动化自检报告生成
- moc_audit：自动扫描所有 MOC 的 relates/relates_core
- index_rebuild：自动验证 cross_index/index.json 一致性
- link_validation：基于索引的链接有效性检查

### 新增检查项
- 9.4 术语统一表存在性检查
- 7.10 ADM 三字段强制检查
- 3.2 目录链接 MOC 指向检查

### 预期分数演进
- 当前（v1.3）: 30/75 (40%)
- 08-14 中期: 45/75 (60%)
- 08-21 末期: 55/75 (73%)
- 08-28 终验: 62/75 (83%) ← 目标
"@
}

foreach ($vol in $trackers.Keys) {
    $path = "_governance\WinClawAI_白皮书-v1.6_修订中\$vol\修订追踪.md"
    Set-Content $path $trackers[$vol] -Encoding UTF8
    Write-Host "  ✅ $vol\修订追踪.md" -ForegroundColor Green
}

# --- Step 7: 提交 Phase 1 启动 ---
Write-Host "`n[Step 7] 提交 v1.6 修订启动..." -ForegroundColor Yellow
git add -A
git commit -m "docs: Launch v1.6 Whitepaper Revision (ADR-2026-021)

- Create 8-volume revision workspace with tracking files.
- Migrate ADR-2026-021 to _governance/ADR/ (accepted).
- Create 术语统一表.md (glossary, 4 categories).
- Establish 设计思想溯源 framework.
- 14 revision items tracked (6 P0 + 5 P1 + 3 P2).
- Phase 1 (规范冻结): 2026-07-29 ~ 08-07.
- Phase 2 (内容建设): 2026-08-07 ~ 08-21.
- Phase 3 (验收冲刺): 2026-08-21 ~ 08-28.
- Target: Acceptance v1.4 score >= 60/75 by 2026-08-28.
- Baseline: Acceptance v1.3 score 30/75 (2026-07-29)."

Write-Host "`n🎉 v1.6 白皮书修订流程已正式启动！" -ForegroundColor Green
Write-Host "`n📋 修订总纲：" -ForegroundColor Cyan
Write-Host "   _governance\WinClawAI_白皮书-v1.6_修订中\README.md" -ForegroundColor White
Write-Host "`n📊 当前进度看板：" -ForegroundColor Cyan
Write-Host "   Phase 1 (规范冻结): [█.........]  1/14  (7%)" -ForegroundColor Yellow
Write-Host "   Phase 2 (内容建设): [..........]  0/6   (0%)" -ForegroundColor Gray
Write-Host "   Phase 3 (验收冲刺): [..........]  0/5   (0%)" -ForegroundColor Gray
Write-Host "   总体进度:       [█.........]  1/25  (4%)" -ForegroundColor Yellow
Write-Host "`n📝 下一步行动：" -ForegroundColor Cyan
Write-Host "   1. 逐卷编写 P0 修订条款（截止 08-07）" -ForegroundColor White
Write-Host "   2. 占位文件转正（Phase 2: 08-07 ~ 08-21）" -ForegroundColor White
Write-Host "   3. v1.4 验收脚本升级（Phase 2 并行）" -ForegroundColor White
Write-Host "   4. 终验冲刺（08-21 ~ 08-28）" -ForegroundColor White
Write-Host "`n🎯 终验目标：62/75（83%）— 治理达标（建设中）" -ForegroundColor Green
