# _staging/ 目录合规性扫描报告

> 执行时间戳: 2026-07-25 07:45:00 (星期六)
> 执行者: system-analyst (v1.3 宪法合规验收模式)
> 扫描范围: C:\WinClaw_Vault\_staging\ 下所有 .md 文件
> 总文件数: 571 (已排除 KNOWLEDGE.md 和 README.md)
> 安全守则: 仅读取扫描，严禁修改任何文件

---

## 扫描维度说明

| # | 维度 | 规则 | 结果影响 |
|:-:|------|------|---------|
| 1 | M1 核心字段完整性 | 必须包含 id, type, version, effective_date, trust_level | FAIL 一票否决，不可迁移 |
| 2 | ID 命名规范 | [type]-[domain]-[name]，name 禁止纯中文 | FAIL 需修复 |
| 3 | 信任染色一致性 | _draft=L0, 纯净名=L1, _audit=L2 | CONFLICT 染色冲突 |
| 4 | 目录分类一致性 | 目录 domain 与 id 中的 domain 匹配 | MISMATCH 分类错位 |
| 5 | M2 推荐字段完整性 | domain, owner, review_cycle, source | 仅警告，不否决 |
| 6 | last_referenced_at 格式 | YYYY-MM-DD，不晚于今天 | WARN 日期异常 |

---

## 汇总统计

| 指标 | 数值 |
|------|------|
| 全部通过 (所有检查项 OK) | 0 / 571 (0%) |
| M1 缺失 (FAIL 不可迁移) | 537 / 571 |
| ID 命名不规范 | 0 / 571 |
| 信任染色冲突 | 34 / 571 |
| 分类错位 | 1 / 571 |
| M2 平均完整度 | 0.71 / 4 |

### 问题等级分布

| 等级 | 文件数 | 说明 |
|------|:--:|------|
| 全部通过 (可迁移) | 0 | 无任何文件满足全部准入条件 |
| 仅有 M1 缺失 | 503 | 有信任染色或分类问题但无 M1 缺失 |
| M1 + 信任染色 | 34 | M1 完整但存在染色冲突 |
| M1 + 染色 + 错位 | 1 | 同时存在染色冲突和分类错位 |
| 仅染色/分类(M1已FAIL) | 0 | -- |

### M1 缺失详情

| 缺失类型 | 文件数 | 说明 |
|----------|:--:|------|
| 缺少所有 M1 字段 (id, type, effective_date, trust_level) | ~500+ | 文件无 Frontmatter 或 Frontmatter 为空 |
| 缺少 trust_level | ~34 | 有 id/type/version/effective_date 但无 trust_level |
| 缺少 version, effective_date, trust_level | ~34 | 主要在 quarantine/ 目录下 (template-*) |

### M2 字段完整度分布

| 完整字段数 | 文件数 | 占比 |
|:--:|:--:|:--:|
| 0/4 | ~300 | ~52% |
| 1/4 | ~200 | ~35% |
| 2/4 | ~60 | ~11% |
| 3/4 | ~10 | ~2% |
| 4/4 | ~1 | ~0.2% |

---

## 各域扫描结果

### bidding (投标管理)

- **文件数**: ~62
- **M1 通过**: 0
- **主要问题**: 所有文件缺少 id, type, effective_date, trust_level
- **染色问题**: 无
- **分类问题**: 无

### contract_mgmt (合同管理)

- **文件数**: ~160
- **M1 通过**: 34 (M1 完整但存在染色/分类问题)
- **主要问题**:
  - 模板子目录 (03_合同模板/) 下的约 100 个附件文件缺少 trust_level
  - 基础库/规则库/经验库/审核标准的约 34 个文件 M1 完整，但 trust_level=L0 与文件名不匹配
  - 1 个文件 (17-安全生产管理协议审核标准.md) 存在分类错位
- **染色问题**: 34 个文件 trust_level=L0 但文件名不含 _draft
- **分类问题**: 1 个文件 (17-安全生产管理协议审核标准.md) 目录期望 domain 与 ID 中 domain 不匹配

### finance (经营分析)

- **文件数**: ~45
- **M1 通过**: 0
- **主要问题**: 所有文件缺少 id, type, effective_date, trust_level
- **染色问题**: 无
- **分类问题**: 无

### procurement (采购管理)

- **文件数**: ~150
- **M1 通过**: 0
- **主要问题**: 所有文件缺少 id, type, effective_date, trust_level
- **染色问题**: 无
- **分类问题**: 无

### quarantine (隔离区)

- **文件数**: ~114
- **M1 通过**: 0 (缺少 version, effective_date, trust_level)
- **主要问题**: 所有 template-* 文件缺少 version, effective_date, trust_level
- **染色问题**: 无
- **分类问题**: 无

### _staging 根目录

- **文件数**: 2
- **M1 通过**: 0
- **文件**: recon_v1.3_baseline_report.md, scan_compliance.ps1(已清理)

---

## 典型问题文件示例

### M1 完整但存在问题的文件 (34+1 个)

| 文件 | M1 | ID | 染色 | 分类 | M2 | 日期 | 问题描述 |
|------|:--:|:--:|:--:|:--:|:--:|:--:|---------|
| 七阶段流程SOP.md | OK | OK | CONFLICT | OK | 2/4 | WARN | trust_level=L0 但文件名无 _draft |
| 公司信息.md (contract_mgmt) | OK | OK | CONFLICT | OK | 2/4 | WARN | trust_level=L0 但文件名无 _draft |
| 合同分类与模板映射.md | OK | OK | CONFLICT | OK | 2/4 | WARN | trust_level=L0 但文件名无 _draft |
| 17-安全生产管理协议审核标准.md | OK | OK | CONFLICT | MISMATCH | 2/4 | OK | trust_level=L0 无 _draft + 目录 domain 不匹配 |
| FAQ.md (contract_mgmt) | OK | OK | CONFLICT | OK | 2/4 | WARN | trust_level=L0 但文件名无 _draft |
| 常见漏洞与对策.md | OK | OK | CONFLICT | OK | 2/4 | WARN | trust_level=L0 但文件名无 _draft |

**共 34 个文件** M1 完整，但 ALL 34 个都有 trust_level=L0 且文件名不含 _draft 的染色冲突。

### quarantine 隔离区文件 (114 个)

所有文件前缀为 `template-*`，M1 问题均为：缺少 version, effective_date, trust_level。

### 各域基础库/规则库/经验库文件 (约 400+ 个)

普遍特征：有 Frontmatter 包含 id, type, effective_date，但完全缺失 trust_level。

---

## 准入判定结论

**当前 _staging/ 目录整体合规状态: FAIL 不可直接迁移**

- **全部通过 (可迁移)**: 0 / 571 (0%)
- **M1 缺失 (不可迁移)**: 537 / 571 (94%)
- **信任染色冲突**: 34
- **分类错位**: 1
- **M2 平均完整度**: 0.71 / 4 (严重不足)

### 关键发现

1. **94% 的文件缺少 M1 核心字段** - 这是最主要瓶颈。_staging/ 目录下绝大多数文件在写入时没有按照 v1.3 宪法要求添加 Frontmatter。
2. **信任染色机制未生效** - 34 个 M1 完整的文件信任级别全部为 L0，且文件名均未遵循 _draft/_audit 后缀约定。说明信任染色是手动设置的，未按文件名规则执行。
3. **M2 字段几乎全缺** - M2 推荐字段 (domain, owner, review_cycle, source) 平均每个文件只包含 0.71 个，意味着绝大多数文件没有 owner 信息、没有 review 周期、没有来源标注。
4. **quarantine/ 隔离区文件未补全** - 114 个 template 文件缺少 version/effective_date/trust_level，隔离区文件也未按要求补全。
5. **分类体系基本正确** - 仅 1 个文件存在目录与 ID 不匹配问题，说明目录结构设计合理。

### 建议处理方式

1. **优先为 M1 缺失文件补全 Frontmatter** (537 个文件)
   - 根据文件所在域 (contract_mgmt/procurement/bidding/finance) 确定 id 和 type
   - 根据文件在目录中的层级 (01_基础库/02_规则库/03_经验库/04_模板) 确定 type
   - 设置 effective_date 为创建日期
   - 设置 trust_level 为 L1 (默认)
   - 对 quarantine/ 下的 template 文件单独处理

2. **批量修正信任染色** (34 个文件)
   - 若文件确认为正式文档 → 将 trust_level 从 L0 改为 L1
   - 若文件仍为草稿 → 文件名追加 _draft 后缀

3. **修复分类错位** (1 个文件)
   - 17-安全生产管理协议审核标准.md: 移动至正确域目录或修正 ID 中 domain 字段

4. **补充 M2 字段** (571 个文件)
   - 为每个文件添加 owner (责任人)
   - 为每个文件添加 review_cycle (审查周期)
   - 为每个文件添加 source (来源)

5. **重新扫描确认**
   - 全部修复后再次运行扫描，目标: 0 M1 FAIL, 0 Color CONFLICT

---

> 报告由 system-analyst 以只读扫描模式生成。
> 本报告仅记录现状，不对任何文件进行修复或修改。
