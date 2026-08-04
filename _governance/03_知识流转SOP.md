---
doc_id: GOV-010
type: rule
title: 知识流转SOP
domain: governance
status: active
created: 2026-08-04
trust_level: L2
---
# 知识流转 SOP v1.2

> id: flow-sop
> title: 知识流转SOP
> type: rule
> status: approved
> owner: system-analyst
> created: 2026-07-24
> updated: 2026-07-24
> tags: [governance, workflow, knowledge-flow, standard-operating-procedure]
> related: [kb-constitution, dir-spec, template-library]

---

## 一、知识流转全貌

```
                    ┌─────────────────────────────────────────────┐
                    │           业务智能体开工                    │
                    │  (生成知识内容 → 写入 _staging/)            │
                    └──────────────────┬──────────────────────────┘
                                       │
                    ┌──────────────────▼──────────────────────────┐
                    │           文件质量自检                        │
                    │  (Frontmatter 校验 + 命名检查 + 目录检查)     │
                    └──────────────────┬──────────────────────────┘
                                       │
                    ┌──────────────────▼──────────────────────────┐
                    │           审核队列                            │
                    │  system-analyst 定期扫描 _staging/            │
                    └──────────────────┬──────────────────────────┘
                                       │
                    ┌──────────────────▼──────────────────────────┐
                    │         审核决策（system-analyst）            │
                    └───────┬───────────────────┬──────────────────┘
                            │                   │
                    ┌───────▼──────┐    ┌───────▼──────────┐
                    │  审核通过 ✅   │    │  审核不通过 ❌     │
                    └───────┬──────┘    └───────┬──────────┘
                            │                   │
                    ┌───────▼──────┐    ┌───────▼──────────┐
                    │ 移至 _approved │    │ 退回 _staging     │
                    │ 打 status:     │    │ 标注 needs_revision│
                    │ approved      │    │ 追加审核意见       │
                    └──────────────┘    └──────────────────┘
```

## 二、详细操作流程

### 2.1 知识生成（AI 智能体）

**步骤 1：确定知识类型和业务域**

智能体根据任务性质确定知识归属：
- 合同相关 → `contract` 智能体 → `_staging/contract_mgmt/`
- 采购相关 → `procurement` 智能体 → `_staging/procurement/`
- 投标相关 → `bid` 智能体 → `_staging/bidding/`
- 经营分析 → `analysis` 智能体 → `_staging/finance/`

**步骤 2：创建文件**

```
# 命名格式：<类型>-<主题>-<YYYYMMDD>.md
# 示例：contract-服务器采购评审-20260724.md
```

**步骤 3：填写 Frontmatter**

```yaml
---
id: contract-server-purchase-20260724
title: 服务器采购合同评审
type: contract
status: staging
owner: contract
created: 2026-07-24
updated: 2026-07-24
tags: [合同评审, 服务器采购]
related: []
---
```

**步骤 4：编写正文内容**

按照对应模板（见 `02_文件模板库.md`）编写正文。

**步骤 5：写入文件**

使用文件写入工具写入到对应的 `_staging/` 子目录。

### 2.2 质量自检（AI 智能体）

文件写入后，生成智能体需进行自检：

| 检查项 | 规则 |
|--------|------|
| Frontmatter 完整性 | 必填字段是否齐全 |
| Frontmatter 格式 | YAML 格式是否正确 |
| 文件命名 | 是否符合 `<类型>-<主题>-<YYYYMMDD>.md` |
| 目录正确性 | 是否在正确的业务域子目录 |
| 类型标识 | `type` 是否与业务域匹配 |

**自检不通过** → 在文件中追加整改说明，重新生成。

### 2.3 审核流程（system-analyst）

**步骤 1：扫描待审队列**

system-analyst 定期（每日或收到审核请求时）扫描 `_staging/` 下所有 `status: staging` 的文件。

**步骤 2：审核维度**

| 维度 | 检查内容 |
|------|---------|
| 准确性 | 内容是否符合事实、法规、业务规则 |
| 完整性 | 是否覆盖必要字段，是否有遗漏 |
| 规范性 | 命名、Frontmatter、目录是否合规 |
| 可追溯性 | 是否有来源引用和依据 |
| 模板符合度 | 是否使用了对应模板格式 |

**步骤 3：审核决策**

#### A. 审核通过

1. 移动文件：`_staging/<域>/xxx.md` → `_approved/<域>/xxx.md`
2. 更新 Frontmatter：
   ```yaml
   status: approved
   updated: <YYYY-MM-DD>
   owner: <system-analyst 确认的 owner>
   ```
3. 记录审核日志：
   ```
   ✅ [审核通过] xxx.md — system-analyst @ YYYY-MM-DD
   审核人：system-analyst
   审核结果：通过
   审核意见：内容完整，格式规范，风险识别准确。
   ```

#### B. 审核不通过

1. 文件保留在 `_staging/<域>/` 不动
2. 更新 Frontmatter：
   ```yaml
   status: needs_revision
   updated: <YYYY-MM-DD>
   ```
3. 在文件顶部追加审核意见：
   ```markdown
   > ⚠️ **审核不通过** — system-analyst @ 2026-07-24
   > 原因：Frontmatter 缺少 tags 字段；文件命名不符合规范
   > 修改建议：
   > 1. 补充 tags 字段，至少添加 2 个标签
   > 2. 将文件名改为 rule-采购需求审查规范-20260724.md
   ```
4. 通知生成智能体重新提交审核

### 2.4 归档流程

**触发条件**（任一满足即可）：
1. 被新版替代且旧版仍有追溯价值
2. 业务规则已失效
3. 超过保留期限（默认 2 年）

**操作步骤**：
1. 更新 Frontmatter：
   ```yaml
   status: archived
   updated: <YYYY-MM-DD>
   ```
2. 在文件名前添加 `[ARCHIVED]-` 前缀
3. 移动文件：`_approved/<域>/xxx.md` → `_archive/L0_graveyard/[ARCHIVED]-xxx.md`
4. 记录归档日志

### 2.5 根目录门禁

**门禁脚本运行周期**：每 5 分钟（由健康探针 cron 任务触发）

**处理规则**：
1. 扫描 `C:\WinClaw_Vault/` 根目录
2. 排除系统文件（`.openclaw/`、`openclaw.json`、身份文件等）
3. 发现业务文件 → 移至 `_archive/L0_graveyard/`
4. 记录到 `audit.log`

---

## 三、审核检查清单（Checklist）

system-analyst 审核时需逐项检查：

### A. 格式检查

- [ ] Frontmatter 存在且格式正确
- [ ] 必填字段完整（id, title, type, status, owner, created, updated, tags）
- [ ] 文件命名符合规范
- [ ] 文件放置在正确的业务域子目录

### B. 内容检查

- [ ] 标题与内容一致
- [ ] 数据准确，无矛盾
- [ ] 关键结论有数据支撑
- [ ] 风险提示完整
- [ ] 附件/引用完整

### C. 业务检查

- [ ] 业务规则引用正确
- [ ] 合规性检查无遗漏
- [ ] 结论有明确的行动建议
- [ ] 涉及多公司主体的内容已正确标注

### D. 安全检查

- [ ] 无 `[绝密]` 数据泄露
- [ ] 无外部 API 敏感信息
- [ ] 无未经脱敏的客户数据

---

## 四、操作命令参考

### 4.1 文件操作命令（PowerShell）

```powershell
# 列出 _staging 下所有待审核文件
Get-ChildItem -Path "C:\WinClaw_Vault\_staging" -Recurse -Filter "*.md" |
  Where-Object { (Select-String -Path $_.FullName -Pattern "^status: staging" -Quiet) }

# 移动文件（审核通过）
Move-Item -Path "C:\WinClaw_Vault\_staging\contract_mgmt\xxx.md" `
            -Destination "C:\WinClaw_Vault\_approved\contract_mgmt\xxx.md"

# 移动文件（归档）
Move-Item -Path "C:\WinClaw_Vault\_approved\contract_mgmt\xxx.md" `
            -Destination "C:\WinClaw_Vault\_archive\L0_graveyard\[ARCHIVED]-xxx.md"

# 扫描根目录业务文件
Get-ChildItem -Path "C:\WinClaw_Vault" -File |
  Where-Object { $_.Name -notmatch '^\.(openclaw|obsidian|golden|json\b)' }

# 清理 _staging/temp/ 下超过 24h 的文件
Get-ChildItem -Path "C:\WinClaw_Vault\_staging\temp" -File |
  Where-Object { $_.LastWriteTime -lt (Get-Date).AddHours(-24) }
```

### 4.2 文件移动方向规则

```
_staging/<域>/ → _approved/<域>/    (审核通过)
_staging/<域>/ → _staging/quarantine/      (审核不通过，隔离)
_staging/<域>/ → _archive/L0_graveyard/          (超期未审核)
_approved/<域>/ → _archive/L0_graveyard/         (被替代归档)
根目录 → _archive/L0_graveyard/                  (门禁回收)
```

---

## 五、常见问题处理

| 问题 | 处理方式 |
|------|---------|
| 文件生成后无人审核 | 健康探针 48 小时未触发审核 → 告警通知李培林 |
| 审核意见有争议 | system-analyst 提出建议，最终由李培林裁定 |
| 紧急知识需要快速上线 | 先写入 `_approved/`，后续 24 小时内补审 |
| 文件被误删 | 从 Git 历史恢复（v1.2 开始版本控制） |
| 跨域知识 | 由主智能体协调，写入 `_approved/shared/` |
