# Batch processor for contract_mgmt - Batch 1
# Processes 01_基础库 (6 files) + 02_规则库/审核标准 (first 9 of 17)

$base = "C:\WinClaw_Vault"
$src = "$base\_staging\contract_mgmt"
$dst = "$base\_approved\contract_mgmt"

# Ensure destination exists
if (!(Test-Path $dst)) { New-Item -ItemType Directory -Path $dst -Force | Out-Null }

# Define files to process: [sourcePath, type, topic, date, status, tags]
$batch = @(
    # 01_基础库 files
    @{src="01_基础库\七阶段流程SOP.md";        type="rule";      topic="七阶段流程SOP";           date="2026-07-24"; status="approved"; tags=@("合同管理", "SOP", "审核流程")}
    @{src="01_基础库\公司信息.md";              type="note";     topic="公司信息";               date="2026-05-29"; status="approved"; tags=@("合同管理", "公司信息")}
    @{src="01_基础库\合同分类与模板映射.md";      type="rule";      topic="合同分类与模板映射";       date="2026-05-29"; status="approved"; tags=@("合同管理", "分类", "模板映射")}
    @{src="01_基础库\合同台账字段定义.md";        type="rule";      topic="合同台账字段定义";         date="2026-06-02"; status="approved"; tags=@("合同管理", "台账", "字段定义")}
    @{src="01_基础库\合同编码体系.md";            type="rule";      topic="合同编码体系";            date="2026-05-29"; status="approved"; tags=@("合同管理", "编码")}
    @{src="01_基础库\术语与定义.md";              type="note";     topic="合同术语与定义";          date="2026-05-29"; status="approved"; tags=@("合同管理", "术语")}

    # 02_规则库/审核标准 files (01-09)
    @{src="02_规则库\审核标准\01-物资采购审核标准.md";       type="rule"; topic="物资采购审核标准";       date="2026-05-29"; status="approved"; tags=@("合同管理", "审核标准", "物资采购")}
    @{src="02_规则库\审核标准\02-设备采购审核标准.md";       type="rule"; topic="设备采购审核标准";       date="2026-05-29"; status="approved"; tags=@("合同管理", "审核标准", "设备采购")}
    @{src="02_规则库\审核标准\03-设备维修审核标准.md";       type="rule"; topic="设备维修审核标准";       date="2026-05-29"; status="approved"; tags=@("合同管理", "审核标准", "设备维修")}
    @{src="02_规则库\审核标准\04-零星工程维修审核标准.md";   type="rule"; topic="零星工程维修审核标准";   date="2026-05-29"; status="approved"; tags=@("合同管理", "审核标准", "零星工程")}
    @{src="02_规则库\审核标准\05-检测技术服务审核标准.md";   type="rule"; topic="检测技术服务审核标准";   date="2026-05-29"; status="approved"; tags=@("合同管理", "审核标准", "检测技术")}
    @{src="02_规则库\审核标准\06-运输服务审核标准.md";       type="rule"; topic="运输服务审核标准";       date="2026-05-29"; status="approved"; tags=@("合同管理", "审核标准", "运输服务")}
    @{src="02_规则库\审核标准\07-处置服务审核标准.md";       type="rule"; topic="处置服务审核标准";       date="2026-05-29"; status="approved"; tags=@("合同管理", "审核标准", "处置服务")}
    @{src="02_规则库\审核标准\08-劳务服务审核标准.md";       type="rule"; topic="劳务服务审核标准";       date="2026-05-29"; status="approved"; tags=@("合同管理", "审核标准", "劳务服务")}
    @{src="02_规则库\审核标准\09-劳务派遣审核标准.md";       type="rule"; topic="劳务派遣审核标准";       date="2026-05-29"; status="approved"; tags=@("合同管理", "审核标准", "劳务派遣")}
)

$results = @()
$errors = @()

foreach ($item in $batch) {
    $srcPath = Join-Path $src $item.src
    $topic = $item.topic
    $type = $item.type
    $dateStr = $item.date -replace "-", ""
    $status = $item.status
    $tags = $item.tags

    # Generate new filename
    $newName = "$type-$topic-$dateStr.md"
    $newPath = Join-Path $dst $newName

    # Generate id
    $safeTopic = $topic -replace "[^a-zA-Z0-9\u4e00-\u9fff_-]", ""
    $id = "contract-$safeTopic"

    if (Test-Path $srcPath) {
        # Read full content
        $content = Get-Content $srcPath -Raw -Encoding UTF8

        # Strip existing Frontmatter (between --- delimiters at start)
        if ($content -match '^---[\s\S]*?---\s*\n?') {
            $content = $content -replace '^---[\s\S]*?---\s*\n?', ''
        }

        # Build new Frontmatter
        $createdDate = $item.date
        $tagStr = ($tags | ForEach-Object { "{$_}" }) -join ", "

        $newFrontmatter = @"---
id: $id
title: $topic
type: $type
status: $status
owner: contract
created: $createdDate
updated: $createdDate
tags: [$($(($tags | ForEach-Object { "`"$_`"" }) -join ", "))]
related: []
reviewed_by: system-analyst
reviewed_date: 2026-07-24
---
"@

        # Combine new Frontmatter + content
        $newContent = $newFrontmatter.TrimEnd() + "`n`n" + $content.TrimStart()

        # Write to destination
        try {
            # Use UTF8 without BOM
            $utf8NoBom = New-Object System.Text.UTF8Encoding $false
            [System.IO.File]::WriteAllText($newPath, $newContent, $utf8NoBom)
            
            $results += [PSCustomObject]@{
                Original = $item.src
                NewName = $newName
                Type = $type
                Status = $status
                Size = $newContent.Length
            }
            Write-Host "✅ $($item.src) → $newName" -ForegroundColor Green
        } catch {
            $errors += "$($item.src): $($_.Exception.Message)"
            Write-Host "❌ $($item.src): $($_.Exception.Message)" -ForegroundColor Red
        }
    } else {
        $errors += "$($item.src): File not found"
        Write-Host "❌ $($item.src): File not found" -ForegroundColor Red
    }
}

Write-Host "`n=== Batch 1 Summary ===" -ForegroundColor Cyan
Write-Host "Total processed: $($results.Count)" -ForegroundColor Yellow
Write-Host "Errors: $($errors.Count)" -ForegroundColor Yellow
Write-Host ""
$results | Format-Table Original, NewName, Type, Status -AutoSize

if ($errors.Count -gt 0) {
    Write-Host "`n=== Errors ===" -ForegroundColor Red
    $errors | ForEach-Object { Write-Host $_ }
}
