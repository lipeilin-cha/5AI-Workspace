# ============================================================
# 修复补丁：Phase 0.6.1 - 精准适配旧 D:\5AI-Workspace 结构
# 原因：上一版错误使用了 business_vault，实际应为 01_业务库
# ============================================================

Write-Host "🚨 开始执行修复补丁，精准迁移遗漏文件..." -ForegroundColor Yellow

# -------- 1. 确认旧目录的真实结构 --------
$oldRoot = "D:\5AI-Workspace"
$oldBizRoot = "$oldRoot\01_业务库"          # 正确路径（原脚本错写为 business_vault）
$oldCoreRoot = "$oldRoot\02_内核"            # 正确路径（原脚本错写为 core）
$oldToolsRoot = "$oldRoot\tools"             # 正确路径
$oldEntryRoot = "$oldRoot\00_入口"           # 正确路径
$oldCrossRoot = "$oldRoot\cross_index"       # 正确路径（如果有）

# 新目标路径
$newRoot = "D:\5AI-Workspace"
$newBizExecRoot = "$newRoot\01_手脚_WinClaw\01_业务执行库"
$newBrainBizRoot = "$newRoot\00_大脑_Obsidian\01_业务知识库"
$newConstitutionRoot = "$newRoot\00_大脑_Obsidian\00_宪法与进化"
$newToolboxRoot = "$newRoot\01_手脚_WinClaw\03_工具箱\02_知识同步"
$newTempRoot = "$newRoot\00_大脑_Obsidian\03_临时项目区"

# -------- 2. 迁移业务数据（从 01_业务库 到 新执行库） --------
Write-Host "`n📦 迁移业务数据（01_业务库 -> 新执行库）..." -ForegroundColor Cyan

# 旧业务库下的中文文件夹名 -> 新执行库编号文件夹
$bizFixMap = @{
    "合同管理库" = "01_合同管理执行库"
    "采购管理库" = "02_采购管理执行库"
    "投标管理库" = "03_投标管理执行库"
    "经营分析库" = "04_经营分析执行库"
    "水文管理库" = "05_水文管理执行库"
}

foreach ($oldName in $bizFixMap.Keys) {
    $src = Join-Path $oldBizRoot $oldName
    $dst = Join-Path $newBizExecRoot $bizFixMap[$oldName]
    if (Test-Path $src) {
        Write-Host "  📁 正在补齐 $oldName ..." -ForegroundColor Gray
        # 使用 robocopy 复制所有文件（包括子目录结构），/E 保留子目录，/COPY:DAT 复制数据/属性/时间戳
        robocopy $src $dst /E /COPY:DAT /R:1 /W:1 /NP
        Write-Host "  ✅ $oldName 数据已补齐" -ForegroundColor Green
    } else {
        Write-Host "  ⚠️ 旧目录 $src 不存在，跳过" -ForegroundColor Yellow
    }
}

# -------- 3. 迁移各业务线 SOUL（从 02_内核 或 业务库内） --------
Write-Host "`n📜 补齐业务 SOUL 文件..." -ForegroundColor Cyan

# 来源：可能在 02_内核 下，也可能在 01_业务库 各自目录下，我们双重保险
foreach ($oldName in $bizFixMap.Keys) {
    $newId = $bizFixMap[$oldName] -replace "执行库", ""  # 提取编号部分，如 01_合同管理
    $dstSoul = "$newBrainBizRoot\$newId\20_审核规则\SOUL.md"
    
    # 优先从 02_内核 找（如果存在）
    $srcSoul1 = "$oldCoreRoot\$oldName\SOUL.md"
    # 其次从 01_业务库 找
    $srcSoul2 = "$oldBizRoot\$oldName\SOUL.md"
    
    if (Test-Path $srcSoul1) {
        Copy-Item $srcSoul1 $dstSoul -Force
        Write-Host "  ✅ 从 02_内核 迁移 $oldName SOUL" -ForegroundColor Green
    } elseif (Test-Path $srcSoul2) {
        Copy-Item $srcSoul2 $dstSoul -Force
        Write-Host "  ✅ 从 01_业务库 迁移 $oldName SOUL" -ForegroundColor Green
    } else {
        Write-Host "  ⚠️ 未找到 $oldName 的 SOUL.md，跳过" -ForegroundColor Yellow
    }
}

# -------- 4. 迁移主智能体 SOUL（从 02_内核 或 根目录） --------
Write-Host "`n📜 补齐主智能体 SOUL..." -ForegroundColor Cyan
$dstMainSoul = "$newConstitutionRoot\SOUL_主智能体.md"
if (Test-Path "$oldCoreRoot\main\SOUL.md") {
    Copy-Item "$oldCoreRoot\main\SOUL.md" $dstMainSoul -Force
    Write-Host "  ✅ 主 SOUL 已从 02_内核 迁移" -ForegroundColor Green
} elseif (Test-Path "$oldRoot\SOUL.md") {
    Copy-Item "$oldRoot\SOUL.md" $dstMainSoul -Force
    Write-Host "  ✅ 主 SOUL 已从根目录迁移" -ForegroundColor Green
} else {
    Write-Host "  ⚠️ 未找到主 SOUL，跳过" -ForegroundColor Yellow
}

# -------- 5. 迁移工具脚本 --------
Write-Host "`n🛠️ 补齐工具脚本..." -ForegroundColor Cyan
if (Test-Path $oldToolsRoot) {
    robocopy $oldToolsRoot $newToolboxRoot /E /COPY:DAT /R:1 /W:1 /NP
    Write-Host "  ✅ 工具脚本已补齐" -ForegroundColor Green
} else {
    Write-Host "  ⚠️ 旧 tools 目录不存在" -ForegroundColor Yellow
}

# -------- 6. 迁移旧原子笔记（00_入口/Notes） --------
Write-Host "`n📝 补齐原子笔记..." -ForegroundColor Cyan
if (Test-Path "$oldEntryRoot\Notes") {
    robocopy "$oldEntryRoot\Notes" $newTempRoot /E /COPY:DAT /R:1 /W:1 /NP
    Write-Host "  ✅ 原子笔记已补齐至临时项目区" -ForegroundColor Green
} else {
    Write-Host "  ⚠️ 旧原子笔记不存在，跳过" -ForegroundColor Yellow
}

# -------- 7. 迁移 cross_index（共享中枢） --------
Write-Host "`n📊 补齐共享中枢数据..." -ForegroundColor Cyan
if (Test-Path $oldCrossRoot) {
    robocopy $oldCrossRoot "$newRoot\03_共享中枢\00_系统状态" /E /COPY:DAT /R:1 /W:1 /NP
    Write-Host "  ✅ cross_index 已迁移至共享中枢" -ForegroundColor Green
} else {
    Write-Host "  ⚠️ 旧 cross_index 不存在，跳过" -ForegroundColor Yellow
}

# -------- 8. 迁移 HEARTBEAT.md（如果有） --------
if (Test-Path "$oldRoot\HEARTBEAT.md") {
    Copy-Item "$oldRoot\HEARTBEAT.md" "$newRoot\HEARTBEAT.md" -Force
    Write-Host "  ✅ HEARTBEAT.md 已迁移至根目录" -ForegroundColor Green
}

# -------- 9. 迁移 AGENTS_common.md（如果有） --------
if (Test-Path "$oldRoot\AGENTS_common.md") {
    Copy-Item "$oldRoot\AGENTS_common.md" "$newRoot\AGENTS_common.md" -Force
    Write-Host "  ✅ AGENTS_common.md 已迁移至根目录" -ForegroundColor Green
}

Write-Host "`n🎉 修复补丁执行完毕！" -ForegroundColor Green
Write-Host "请检查以下目录，确保文件已到位：" -ForegroundColor Yellow
Write-Host "  合同台账: $newBizExecRoot\01_合同管理执行库" -ForegroundColor White
Write-Host "  主宪法: $newConstitutionRoot" -ForegroundColor White
Write-Host "  工具: $newToolboxRoot" -ForegroundColor White