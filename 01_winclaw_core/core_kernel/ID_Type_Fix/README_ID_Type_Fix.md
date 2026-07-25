# ID-Type 前缀一致性修正 — 使用说明

## 📋 概述

WinClaw v1.3 遗留项处理工具链。扫描 `_approved/` 下所有 `.md` 文件，
找出 `id` 前缀与 `type` 字段不一致的文件，生成修正提案并执行批量修改。

## 📂 文件清单

| 文件 | 作用 |
|------|------|
| `id_type_fix_proposal.py` | 扫描不一致 → 生成修正提案（只读） |
| `id_type_batch_write.py` | 按提案批量修正（支持 --dry-run 预览） |
| `id_type_verify.py` | 修正后验证，输出合规率报告 |

## 🚀 使用方法

### Step 1：生成提案（只读，不修改任何文件）

```powershell
cd C:\WinClaw_Vault\01_winclaw_core\core_kernel
python id_type_fix_proposal.py
```

输出：`C:\WinClaw_Vault\_staging\id_type_fix_proposal.md`

### Step 2：预览修正效果

```powershell
python id_type_batch_write.py --dry-run
```

输出示例：
```
🔧 模式: DRY-RUN（预览）
📂 扫描目录: C:\WinClaw_Vault\_approved
📊 扫描到 XXX 个 .md 文件

  [预览] bidding\01_基础库\术语与定义.md
         type: entity → rule
         id:   entity-bid-术语与定义-... → rule-bid-术语与定义-...

📊 修正结果汇总
   ✅ 已修正: XXX
   ⏭️  跳过:   XX
   ❌ 错误:   0
```

### Step 3：执行写入

```powershell
python id_type_batch_write.py --execute
```

安全机制：
- 每个文件写入前自动备份到 `_archive/id_type_fix_backup_YYYYMMDD/`
- 每个文件写入后回读验证
- 无法判定的文件自动跳过

### Step 4：验证结果

```powershell
python id_type_verify.py
```

预期输出：
```
📊 加权合规率: 100.0%
🎉 恭喜！全部文件 M1 合规 + ID-Type 一致！
```

### Step 5：Git 提交

```powershell
cd C:\WinClaw_Vault
git add -A
git commit -m "v1.3 收官：ID-Type 前缀一致性修正"
```

## 🛡️ 安全机制

1. **提案阶段只读**：`id_type_fix_proposal.py` 不修改任何文件
2. **预览模式**：`--dry-run` 显示将要做的修改，不碰磁盘
3. **自动备份**：`--execute` 模式每个文件备份后才修改
4. **回读验证**：每个文件写入后立即读回确认
5. **紧急回滚**：

```powershell
# 查看备份
Get-ChildItem C:\WinClaw_Vault\_archive\id_type_fix_backup_*\ -Recurse | Select-Object FullName

# 恢复单个文件
Copy-Item "C:\WinClaw_Vault\_archive\id_type_fix_backup_20260725\path\to\file.md" `
          "C:\WinClaw_Vault\_approved\path\to\file.md" -Force
```

## 📋 判定规则

| 文件内容含关键词 | 判定 type | id 前缀 |
|------------------|-----------|----------|
| SOP/工作流/流程/操作手册/逃生舱 | `sop` | `sop-` |
| 法律/法规/条例/办法/规定/制度/手册 | `reg` | `reg-` |
| 案例/教训/FAQ/经验/复盘/对策 | `case` | `case-` |
| 模板/框架/封面 | `template` | `template-` |
| 定义/术语/KPI/指标/标准/规则/模型/引擎 | `rule` | `rule-` |
| 报告/说明/分析/图谱/数据/索引 | `doc` | `doc-` |
| 公司/供应商画像/台账/编码/清单 | `entity` | `entity-` |

## ⚠️ 注意事项

- 无法判定内容性质的文件会被跳过，列入"待人工判定清单"
- 文件名含版本号（v1.0/v2.0）的会保留版本标识
- 修正只动 Frontmatter，绝不修改正文内容
