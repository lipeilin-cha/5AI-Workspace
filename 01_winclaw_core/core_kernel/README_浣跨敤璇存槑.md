# M1 补全操作包 · 使用说明

## 文件清单
| 文件 | 用途 |
|---|---|
| `m1_patch_proposal_v2_20260725.md` | v2 修正版提案（含 204 个文件的完整 ID/type/effective_date 映射） |
| `m1_batch_write.py` | 批量写入脚本（支持 --dry-run 预览 和 --execute 执行） |
| `m1_verify.py` | 写入后自动验证脚本（统计 M1 合规率） |

## 操作步骤（按顺序执行）

### Step 1：预览（不修改任何文件）
```powershell
cd C:\WinClaw_Vault\01_winclaw_core\core_kernel
python m1_batch_write.py --dry-run
```
**预期**：列出 204 个文件，显示"将添加 [id, type, effective_date]"
**检查**：确认没有"文件不存在"的错误

### Step 2：执行写入
```powershell
python m1_batch_write.py --execute
```
**预期**：204 个文件全部 ✅
**安全机制**：每个文件写入前自动备份到 `_archive/m1_patch_backup_20260725/`

### Step 3：验证
```powershell
python m1_verify.py
```
**预期**：M1 总体合规率 = **100%**

### Step 4：提交 Git
```powershell
git add -A
git commit -m "v1.3 M1补全：批量添加204个文件的id/type/effective_date字段"
```

## 紧急回滚
如果写入后发现问题：
```powershell
# 从备份恢复
Get-ChildItem C:\WinClaw_Vault\_archive\m1_patch_backup_20260725\ | ForEach-Object {
    $original = $_.Name -replace "_", "\"
    Copy-Item $_.FullName "C:\WinClaw_Vault\_approved\$original" -Force
}
```

## v2 修正要点
1. ✅ ID 保留版本号（v2/v3 不再撞车）
2. ✅ type 精确映射（sop/doc/reg 不再混用 entity）
3. ✅ effective_date 智能推断（含年份的文件用对应年份）
4. ✅ 全量唯一性检查（204 个 ID 零重复）
