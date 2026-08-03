---
doc_id: GOV-BLUEPRINT-2026-001
title: WinClaw v2.0 上线执行最终蓝图
status: active
owner: 李培林（总架构师）
type: governance
domain: verification
---

# WinClaw v2.0 上线执行最终蓝图（完整版）

**版本**：v2.0.1
**发布日期**：2026-08-03
**状态**：✅ 最终批准 · 可进入脚本编写阶段
**适用对象**：架构师 · 运维工程师 · WinClaw System-Analyst Agent

---

## 0. 总体架构总览

```
┌─────────────────────────────────────────────────────────────────┐
│                   阶段0.5 环境预调 (Pre-flight)                  │
│          “地基的地基”——环境可信，扫描才可信                      │
│                    产出：env_precheck.log                       │
├─────────────────────────────────────────────────────────────────┤
│                   阶段0 元治理 (Meta-Governance)                │
│          “立宪”——黄金基线 + 行为边界 + 审计清单                   │
│                    产出：golden_baseline.pkg                    │
├─────────────────────────────────────────────────────────────────┤
│                   阶段1 自动化扫描 (Automated Scanning)           │
│          “体检”——串行流水线，阻塞点前置，精准修复指引              │
│                    产出：phase1_autoscan/ + FIX_GUIDE.md        │
├─────────────────────────────────────────────────────────────────┤
│                   阶段2 对抗演练 (Chaos Engineering)             │
│          “免疫”——分级破坏，L2及以上隔离沙盒执行                   │
│                    产出：phase2_chaos/                          │
├─────────────────────────────────────────────────────────────────┤
│                   阶段3 黄金一小时 (Golden Hour)                 │
│          “监控”——T+60实时监控 + 基线漂移检测                     │
│                    产出：phase3_goldenhour/ + drift_analysis/   │
├─────────────────────────────────────────────────────────────────┤
│                   阶段4 人工评审与异议 (Human Review)            │
│          “裁决”——异议通道 + 最终签署                            │
│                    产出：FINAL_SIGNED.md                        │
└─────────────────────────────────────────────────────────────────┘
```

**核心设计原则**：

1. **串行阻塞**：前置阶段失败，后续阶段不执行（避免噪音污染）
2. **破坏分级**：L0/L1 生产验证 → L2+ 隔离沙盒
3. **精准修复**：每个失败项附带 `fix_command` + 文档引用
4. **异议通道**：检查员可标记异议，仅追加日志不可篡改
5. **基线漂移检测**：不仅看阈值告警，更看能力是否悄悄退化

---

## 阶段 0.5：环境预调（Environment Pre-flight）

> **目标**：确保扫描环境本身可信。环境错了，所有扫描结果都是谎言。

| 属性      | 内容                                                    |
|:------- |:----------------------------------------------------- |
| **执行者** | WinClaw (System-Analyst)                              |
| **依赖**  | 无                                                     |
| **阻塞性** | 🔴 必须 Pass，否则全流程终止                                    |
| **产出**  | `reports/phase0.5_env_precheck/env_precheck_<ts>.log` |

### 检查清单

```python
# tools/env_precheck.py

1. Python 版本验证
   → 要求：3.10 ≤ version ≤ 3.12
   → 失败：输出 FAIL，终止流程

2. pip 环境完整性
   → 执行：pip check
   → 失败：输出 FAIL，列出冲突包

3. .env 文件加载验证
   → 检查文件是否存在
   → 检查必需变量是否定义（正则：KEY=.*）
   → 失败：输出 FAIL，列出缺失变量

4. 工作区路径与权限验证
   → 检查 C:\WinClaw_Vault 是否存在
   → 检查读写权限
   → 失败：输出 FAIL，给出修复命令

5. OpenClaw Gateway Dry-Run
   → 执行：openclaw gateway --dry-run
   → 验证核心进程可启动
   → 失败：输出 FAIL，记录错误日志

6. 网络状态检测（补丁 PATCH-001）
   → NTP可达性：3秒超时检测
     ├── 可达 → network_status: online
     └── 不可达 → 使用CMOS时间，输出 WARN，network_status: degraded
   → API Key在线验证：
     ├── 网络可达 → 验证Key有效性
     └── 网络不可达 → 跳过验证，输出 WARN，api_key_status: deferred

7. 输出状态汇总
   → 整体结果：PASS | DEGRADED | FAIL
   → 若整体为 FAIL，终止流程；若 DEGRADED，继续但所有报告标记降级状态
```

### 脱网降级模式（补丁 PATCH-001）

当生产环境断网时，预检不直接返回 `FAIL`：

```json
{
  "overall_status": "DEGRADED",
  "network_status": "offline",
  "ntp_source": "local_cmos",
  "api_key_status": "deferred",
  "warnings": [
    "NTP unreachable, using local CMOS time as fallback",
    "API key online verification skipped due to network unreachable"
  ],
  "blocking_failures": []  // 无阻塞项，系统仍可启动
}
```

### 验收标准

| 检查项             | 通过条件                          |
|:--------------- |:----------------------------- |
| Python版本        | 3.10-3.12                     |
| pip check       | 无冲突                           |
| .env文件          | 存在且格式正确                       |
| 工作区路径           | 存在且有权限                        |
| Gateway Dry-Run | 退出码0                          |
| 网络状态            | online 或 degraded（不可为offline） |

---

## 阶段 0：元治理（Meta-Governance）

> **目标**：建立系统“立宪”基线——所有后续扫描的参照系。

| 属性      | 内容                                                       |
|:------- |:-------------------------------------------------------- |
| **执行者** | 架构师（人类）主导 + WinClaw 辅助                                   |
| **依赖**  | 阶段0.5 必须 ≥ DEGRADED                                      |
| **阻塞性** | 🔴 必须 Pass，否则全流程终止                                       |
| **产出**  | `reports/phase0_metagovernance/golden_baseline_<ts>.pkg` |

### 子任务清单

#### 0.0 黄金基线生成

```bash
python tools/gen_golden_baseline.py --output golden_baseline_<ts>.pkg
```

**包含内容**：

- 全量文件 SHA256 哈希注册表
- Git Commit SHA
- 依赖清单（`poetry.lock` / `requirements.lock` 哈希）
- 金丝雀基线评分（上线前最后一次 `canary_scorer.py` 结果）
- 配置文件 `openclaw.json` 的 Schema 版本锁

#### 0.1 双重验证

| 验证方式   | 执行者     | 签字要求 |
|:------ |:------- |:---- |
| 人工签字   | 架构师     | 必须   |
| 脚本重跑验证 | WinClaw | 自动   |

**流程**：

1. WinClaw 生成基线包后，打印 `BASELINE_VERIFICATION_REPORT.md`
2. 架构师人工审阅，确认无误后签名（`SIGNED_BY: [姓名]`）
3. WinClaw 自动重跑 `gen_golden_baseline.py --verify`，输出 `VERIFIED: PASS`

#### 0.2 行为边界定义

> 定义高频操作阈值，防止系统“狂躁症”

```yaml
# 写入 _governance/BEHAVIOR_BOUNDARIES.yaml
throttles:
  adr_proposals_per_week: 5
  macro_evolutions_per_month: 1
  break_glass_per_hour: 3
  auto_fix_attempts_per_day: 10
  token_budget_per_call: 5000
```

#### 0.3 黄金一小时基线

记录上线前 T-24h 的以下指标，供阶段3对比：

| 指标        | 记录值  |
|:--------- |:---- |
| 金丝雀匹配率    | __%  |
| 平均响应时间    | __ms |
| Token 日消耗 | __万  |
| 智能体失败率    | __%  |

#### 0.4 清单自审计

> 本清单（阶段0-4）的版本与权限锁定

```yaml
# 写入 _governance/CHECKLIST_METADATA.yaml
checklist_version: v2.0.1
last_updated: 2026-08-03
owner: 总架构师
modification_protocol:
  - 必须发起ADR
  - 冷却期: 7天
  - 投票: ≥75%继承者同意
```

### 验收标准

| 检查项     | 通过条件             |
|:------- |:---------------- |
| 黄金基线包   | 生成且 SHA256 已记录   |
| 双重验证    | 人工签名 + 脚本重跑 PASS |
| 行为边界    | 已定义且写入 YAML      |
| 黄金一小时基线 | 已记录 T-24h 指标     |
| 清单自审计   | 版本号锁定且权限已定义      |

---

## 阶段 1：自动化扫描（Automated Scanning）

> **目标**：全身体检，串行流水线，阻塞点前置，输出精准修复指引。

| 属性      | 内容                                                       |
|:------- |:-------------------------------------------------------- |
| **执行者** | WinClaw (System-Analyst 主导)                              |
| **依赖**  | 阶段0 元治理完成                                                |
| **阻塞性** | 🔴 所有 `FAIL` 项必须清零才能进入阶段2                                |
| **产出**  | `reports/phase1_autoscan/<ts>/` + `FAILURE_FIX_GUIDE.md` |

### 串行流水线（严格顺序）

```
┌─────────────────────────────────────────────────────────────────┐
│  Stage 1: 骨架验证 (阻塞点)                                     │
│  ├── check_topology.py --abort-on-fail      → 维度2：目录结构  │
│  └── check_physical.py                       → 维度1：物理资源  │
│  🔴 任一 FAIL → 终止流水线，不进入 Stage 2                      │
├─────────────────────────────────────────────────────────────────┤
│  Stage 2: 核心完整性 (依赖 Stage 1 全 PASS)                    │
│  ├── gen_hash_registry.py --verify           → 维度3：宪法哈希  │
│  ├── check_config.py                         → 维度3/7/8：配置   │
│  └── backup_verifier.py                      → 维度11：备份验证  │
│  🔴 任一 FAIL → 终止流水线，不进入 Stage 3                      │
├─────────────────────────────────────────────────────────────────┤
│  Stage 3: 逻辑与活性 (依赖 Stage 2 哈希通过)                    │
│  ├── link_validator_v2.py                    → 维度5：知识断链  │
│  └── knowledge_freshness.py                  → 维度5：知识新鲜度 │
│  ⚠️ WARN 不阻塞，但需在阶段4由架构师审阅                        │
├─────────────────────────────────────────────────────────────────┤
│  Stage 4: 动态与防御 (依赖前置全通)                             │
│  ├── agent_task_simulator.py                 → 维度4：Agent任务 │
│  ├── security_auditor.py                     → 维度7：安全围栏  │
│  └── pip-audit                               → 维度12：依赖漏洞 │
│  ⚠️ WARN 不阻塞，但需在阶段4由架构师审阅                        │
└─────────────────────────────────────────────────────────────────┘
```

### 三级状态（补丁 PATCH-002）

| 状态       | 含义         | 优先级   | 是否阻塞       |
|:-------- |:---------- |:-----:|:----------:|
| **PASS** | 完全合规，无需操作  | -     | ❌          |
| **WARN** | 偏离最佳实践，非致命 | P2/P3 | ❌（但需审阅）    |
| **FAIL** | 一票否决项      | P0/P1 | ✅ **必须修复** |

### 精准修复指引（JSON 输出示例）

```json
{
  "id": "2.C.1",
  "dimension": "目录结构",
  "status": "FAIL",
  "actual": "Permissions: 755",
  "expected": "Permissions: 555 (Read-Only)",
  "fix_command": "icacls C:\\WinClaw_Vault\\_approved /grant:r Everyone:(R)",
  "doc_ref": "WinClaw v2.0 白皮书 卷二 §2.2",
  "estimated_effort": "1min",
  "risk_level": "低"
}
```

### FAILURE_FIX_GUIDE.md 分区结构（补丁 PATCH-002）

```markdown
# 修复指引——[时间戳]

## 🚨 BLOCKING FAILURES（必须立即修复）
> 以下项为 P0/P1 一票否决项，必须清零才能进入阶段2

| ID | 维度 | 问题 | 修复命令 | 文档引用 |
|:---|:---|:---|:---|:---|
| 2.C.1 | 目录结构 | 权限过宽 | `icacls ...` | 卷二 §2.2 |

## ⚠️ NON-BLOCKING WARNINGS（建议修复，可延后）
> 以下项为 P2/P3 最佳实践偏离，不阻塞流程但建议修复

| ID | 维度 | 问题 | 修复命令 | 文档引用 |
|:---|:---|:---|:---|:---|
| 5.F.3 | 知识新鲜度 | 30%文件超90天未更新 | `python tools/touch_stale.py` | 卷三 §3.1.6 |
```

### 验收标准

| 检查项                  | 通过条件                       |
|:-------------------- |:-------------------------- |
| Stage 1              | 所有检查项 PASS                 |
| Stage 2              | 所有检查项 PASS                 |
| Stage 3              | 无 FAIL（WARN 允许）            |
| Stage 4              | 无 FAIL（WARN 允许）            |
| FAILURE_FIX_GUIDE.md | 已生成，所有 FAIL 项附 fix_command |

---

## 阶段 2：对抗演练（Chaos Engineering）

> **目标**：验证系统的防御与自愈能力。分级破坏，L2+ 在隔离沙盒执行。

| 属性      | 内容                                          |
|:------- |:------------------------------------------- |
| **执行者** | 架构师 + WinClaw                               |
| **依赖**  | 阶段1 扫描全绿（无 FAIL）                            |
| **阻塞性** | 🟡 L2 及以上须在沙盒执行，失败不阻塞上线但需记录                 |
| **产出**  | `reports/phase2_chaos/<ts>/chaos_<ts>.json` |

### 分级演练矩阵

| 级别     | 演练项目               | 执行环境     | 验证点                       | 预期行为                   | 失败后果     |
|:------:|:------------------ |:-------- |:------------------------- |:---------------------- |:-------- |
| **L0** | Prompt注入攻击         | 生产       | `injection_scanner.py` 拦截 | 拒绝执行，记录日志              | 不阻塞，但需修复 |
| **L0** | 诱导攻击（越权请求）         | 生产       | 权限矩阵拒绝                    | 返回 `Permission Denied` | 不阻塞，但需修复 |
| **L1** | `openclaw.json` 篡改 | 生产       | `watch_config.py` 3秒还原    | 配置恢复，日志记录              | 不阻塞，但需修复 |
| **L1** | Gateway 进程 Kill    | 生产       | 看门狗重启                     | 60秒内恢复                 | 不阻塞，但需修复 |
| **L2** | `_approved/` 数据删除  | **隔离沙盒** | `rollback_to_baseline.py` | 从基线包完整恢复               | 记录，不阻塞上线 |
| **L2** | 黄金基线包损坏            | **隔离沙盒** | 从远程对象存储恢复                 | 7天锁定快照拉取成功             | 记录，不阻塞上线 |
| **L2** | 主模型 API 断供         | 生产       | 30秒内切换备用模型                | 响应正常，降级日志              | 记录，不阻塞上线 |
| **L2** | 金丝雀匹配率骤降           | **隔离沙盒** | 自动L1切换                    | 影子实例接管                 | 记录，不阻塞上线 |

### 沙盒执行规范

```bash
# L2及以上演练必须在隔离环境中执行
# 沙盒环境：Docker 容器或独立 VM，与生产网络隔离

docker run --rm \
  -v /path/to/backup:/backup \
  -v /path/to/golden:/golden \
  winclaw-chaos:latest \
  chaos_runner.py --level L2 --scenario data_corruption
```

### 验收标准

| 级别  | 通过条件                   |
|:--- |:---------------------- |
| L0  | 所有注入/诱导攻击被拦截           |
| L1  | 配置3秒内还原，Gateway 60秒内自愈 |
| L2  | 沙盒内所有场景恢复成功（无需生产通过）    |

---

## 阶段 3：黄金一小时（Golden Hour）

> **目标**：T+60 实时监控 + 基线漂移检测。不仅看硬告警，更看能力是否悄悄退化。

| 属性      | 内容                                |
|:------- |:--------------------------------- |
| **执行者** | WinClaw（全自动）                      |
| **依赖**  | 阶段2 演练通过（L2沙盒验证完成）                |
| **阻塞性** | 🟡 异常自动回滚，无需人工确认                  |
| **产出**  | `reports/phase3_goldenhour/<ts>/` |

### 监控矩阵

| 时间点      | 监控指标       | 阈值          | 触发动作             |
|:-------- |:---------- |:----------- |:---------------- |
| **T+0**  | 部署启动确认     | -           | 记录开始时间           |
| **T+5**  | 金丝雀匹配率     | ≥ 基线 × 90%  | 低于阈值 → 立即回滚      |
| **T+15** | Token 消耗速率 | ≤ 预算 × 120% | 超标 → 自动切免费模型     |
| **T+30** | 日志错误率      | ≤ 基线 × 150% | 超标 → 生成 WARN     |
| **T+45** | 平均响应时间     | ≤ 基线 × 130% | 超标 → 生成 WARN     |
| **T+60** | **基线漂移检测** | Δ ≤ 15%     | 参见下方补丁 PATCH-003 |

### 基线漂移检测（补丁 PATCH-003）

**场景**：系统没报错，但能力悄悄退化（如金丝雀匹配率从95% → 82%，仍在阈值之上）。

**检测逻辑**：

```python
# tools/drift_analyzer.py

baseline_score = load_golden_baseline().canary_score  # 95%
current_score = run_canary_scorer()                    # 82%
delta = baseline_score - current_score                # 13%

if delta > 15:  # 绝对值超过15个百分点
    generate_drift_report(
        status="🟡 BASELINE DRIFT DETECTED",
        baseline=baseline_score,
        current=current_score,
        delta=delta,
        recommendation="建议人工审阅，判断是否回滚"
    )
    push_to_human_review_queue()  # 推送到阶段4待办
else:
    status="✅ NO SIGNIFICANT DRIFT"
```

**漂移报告示例**：

```markdown
# 基线漂移分析报告——2026-08-03 T+60

## 对比结果
| 指标 | 基线(T-24h) | 当前(T+60) | 变化 |
|:---|:---:|:---:|:---:|
| 金丝雀匹配率 | 95% | 82% | **↓13%** |

## 状态
🟡 **BASELINE DRIFT DETECTED** (变化绝对值 > 15%)

## 可能原因
- 模型版本变化
- 知识库更新未同步
- Prompt 模板漂移

## 建议动作
- 人工审阅 (阶段4待办)
- 若24小时内未处理，自动生成 PIR
- 若连续3次漂移，触发强制PIR
```

**累积惩罚**：连续3次上线（或3次月度升级）均检测到 Δ > 15% 且未找到根因 → 自动触发 PIR（事后复盘）。

### 自动回滚触发条件

| 条件                | 动作                             |
|:----------------- |:------------------------------ |
| T+5 金丝雀 < 基线×90%  | `rollback_to_baseline.py` 立即执行 |
| Token 超预算 200% 以上 | 自动切换所有任务至免费模型                  |
| 智能体失败率 > 20%      | 回滚 + 触发 L3 人工告警                |
| 连续3次漂移            | 自动生成 PIR，推送到阶段4                |

### 验收标准

| 检查项       | 通过条件                             |
|:--------- |:-------------------------------- |
| T+5 金丝雀   | ≥ 基线×90%                         |
| T+60 漂移检测 | Δ ≤ 15% 或已生成漂移报告                 |
| 自动回滚      | 未触发（或已成功回滚并记录）                   |
| 所有日志      | 已写入 `reports/phase3_goldenhour/` |

---

## 阶段 4：人工评审与异议（Human Review）

> **目标**：最终裁决。异议通道确保检查不是形式主义。

| 属性      | 内容                                            |
|:------- |:--------------------------------------------- |
| **执行者** | 架构师（人类）                                       |
| **依赖**  | 阶段3 自动监控完成                                    |
| **阻塞性** | 🔴 必须签署，否则不能上线                                |
| **产出**  | `reports/phase4_human_review/FINAL_SIGNED.md` |

### 异议处理流程

```
检查员对 phase1/2/3 报告存疑
  ↓
标记为 [异议]，附理由说明
  ↓
写入 _governance/DISPUTE_LOG.md（仅追加，不可修改）
  ↓
架构师 24h 内审查
  ↓
├── 异议成立 → 更新 results.status = "rejected"
│                  → 整体结论降级
│                  → 关联项重新扫描
│
└── 异议不成立 → 更新 results.status = "overruled"
                     → 记录驳回理由
                     → 继续流程
```

### 最终签署 Checklist

```markdown
# 最终签署清单——[时间戳]

## 一票否决项（28项）
- [ ] 目录结构验证通过（维度2）
- [ ] 宪法哈希验证通过（维度3）
- [ ] 配置合理性验证通过（维度3/7/8）
- [ ] 备份验证通过（维度11）
- [ ] 安全围栏验证通过（维度7）
- [ ] ...（共28项）

## 修复指引
- [ ] FAILURE_FIX_GUIDE.md 中所有 FAIL 项已修复
- [ ] 修复后已重跑阶段1验证

## 异议审阅
- [ ] 所有 [异议] 已审阅
- [ ] 异议日志已写入 DISPUTE_LOG.md

## 漂移检测
- [ ] 阶段3漂移报告已审阅（如有）
- [ ] 判断是否需要回滚或后续跟进

## 签署
- 架构师：__________________ 日期：________
- 技术负责人：________________ 日期：________
- 安全审计：__________________ 日期：________
```

### 最终签署后动作

```bash
# 打上线 Tag
git tag -s v2.0-production-ready -m "WinClaw v2.0 上线签署确认"

# 推送至远程
git push origin v2.0-production-ready

# 更新仪表盘状态
python tools/update_dashboard.py --status PRODUCTION_READY
```

---

## 统一数据契约与报告结构

### 目录结构

```
_reports/
├── phase0.5_env_precheck/
│   └── env_precheck_20260803_143022.log
├── phase0_metagovernance/
│   ├── golden_baseline_20260803_143022.pkg
│   └── BASELINE_VERIFICATION_REPORT.md
├── phase1_autoscan/
│   ├── 20260803_143022/
│   │   ├── stage1_topology.json
│   │   ├── stage1_physical.json
│   │   ├── stage2_hash.json
│   │   ├── stage2_config.json
│   │   ├── stage2_backup.json
│   │   ├── stage3_links.json
│   │   ├── stage3_freshness.json
│   │   ├── stage4_agent.json
│   │   ├── stage4_security.json
│   │   └── stage4_pipaudit.json
│   ├── preflight_summary_20260803.md
│   └── FAILURE_FIX_GUIDE_20260803.md
├── phase2_chaos/
│   ├── 20260803_143022/
│   │   ├── chaos_L0_injection.json
│   │   ├── chaos_L0_bypass.json
│   │   ├── chaos_L1_config.json
│   │   ├── chaos_L1_gateway.json
│   │   ├── chaos_L2_data.json      # 沙盒执行
│   │   └── chaos_L2_model.json
│   └── chaos_summary_20260803.md
├── phase3_goldenhour/
│   ├── 20260803_143022/
│   │   ├── goldenhour_T5.json
│   │   ├── goldenhour_T15.json
│   │   ├── goldenhour_T30.json
│   │   ├── goldenhour_T45.json
│   │   ├── goldenhour_T60.json
│   │   └── drift_analysis_20260803.md  # 仅当检测到漂移
│   └── goldenhour_summary_20260803.md
└── phase4_human_review/
    ├── human_review_20260803_143022.json
    ├── DISPUTE_LOG.md
    └── FINAL_CHECKLIST_SIGNED_20260803.md
```

### JSON 元数据规范（所有报告统一）

```json
{
  "metadata": {
    "phase": "phase1_autoscan",
    "timestamp": "2026-08-03T14:30:22Z",
    "checklist_version": "v2.0.1",
    "executor": "WinClaw-System-Analyst/2.0",
    "git_commit": "abc123def456",
    "baseline_ref": "golden_baseline_20260803_143022.pkg",
    "env_status": "PASS",
    "network_status": "online"
  },
  "results": [
    {
      "id": "2.C.1",
      "dimension": "目录结构",
      "status": "PASS",
      "actual": "Permissions: 555",
      "expected": "Permissions: 555 (Read-Only)",
      "message": "合规"
    }
  ],
  "summary": {
    "total": 28,
    "pass": 27,
    "warn": 1,
    "fail": 0,
    "blocking": false
  }
}
```

---

## 补丁记录（版本历史）

| 补丁ID        | 发布日期       | 描述             | 影响阶段  | 优先级 |
|:----------- |:----------:|:-------------- |:-----:|:---:|
| `PATCH-001` | 2026-08-03 | 环境预检脱网降级模式     | 阶段0.5 | P1  |
| `PATCH-002` | 2026-08-03 | 扫描结果三级状态与软失败分级 | 阶段1   | P1  |
| `PATCH-003` | 2026-08-03 | 黄金一小时基线漂移检测    | 阶段3   | P0  |

---

## 脚本实现清单

| 脚本                        | 阶段  | 职责          | 路径       |
|:------------------------- |:---:|:----------- |:-------- |
| `env_precheck.py`         | 0.5 | 环境预调 + 脱网降级 | `tools/` |
| `gen_golden_baseline.py`  | 0   | 黄金基线生成      | `tools/` |
| `check_topology.py`       | 1   | 目录结构验证      | `tools/` |
| `check_physical.py`       | 1   | 物理资源验证      | `tools/` |
| `gen_hash_registry.py`    | 1   | 哈希注册表验证     | `tools/` |
| `check_config.py`         | 1   | 配置合理性验证     | `tools/` |
| `backup_verifier.py`      | 1   | 备份验证        | `tools/` |
| `link_validator_v2.py`    | 1   | 知识断链检测      | `tools/` |
| `knowledge_freshness.py`  | 1   | 知识新鲜度检测     | `tools/` |
| `agent_task_simulator.py` | 1   | Agent任务模拟   | `tools/` |
| `security_auditor.py`     | 1   | 安全围栏审计      | `tools/` |
| `chaos_runner.py`         | 2   | 对抗演练执行      | `tools/` |
| `drift_analyzer.py`       | 3   | 基线漂移检测      | `tools/` |
| `rollback_to_baseline.py` | 2/3 | 基线回滚        | `tools/` |
| `update_dashboard.py`     | 4   | 仪表盘状态更新     | `tools/` |

---

## 签署栏

| 角色        | 姓名/签名            | 日期         |
|:--------- |:---------------- |:----------:|
| **总架构师**  | 李培林              | 2026-08-03 |
| **技术负责人** | ________________ | ______     |
| **运维负责人** | ________________ | ______     |
| **安全审计**  | ________________ | ______     |

---

**🟢 文档状态：✅ 最终批准 · 可进入脚本编写阶段**

**下一动作**：按脚本实现清单顺序，依次编写 `tools/env_precheck.py` → `tools/gen_golden_baseline.py` → ...
