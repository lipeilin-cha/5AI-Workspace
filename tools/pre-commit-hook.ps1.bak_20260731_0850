# WinClaw Vault Pre-commit Hook
# Constitution Amendment "Three Principles" - Mechanism 1
# BLOCK: circle numbers, _staging/, empty files, missing frontmatter
# WARN: MOC changes, placeholder files

$ErrorActionPreference = "Continue"

# vault root: assume hook script is at $vaultRoot\tools\pre-commit-hook.ps1
$vaultRoot = Split-Path -Parent $PSScriptRoot

# circle number codepoints ①-⑰ (U+2460-U+2470)
$circleCodes = @(0x2460,0x2461,0x2462,0x2463,0x2464,0x2465,0x2466,0x2467,0x2468,0x2469,0x246A,0x246B,0x246C,0x246D,0x246E,0x246F,0x2470)

# get staged .md files
$stagedFiles = git diff --cached --name-only --diff-filter=ACM | Where-Object { $_ -like '*.md' }
$blockErrors = @()
$warnings = @()

Write-Host ""
Write-Host "[HOOK] WinClaw Pre-commit -- Constitution Compliance Check"
Write-Host "  vault: $vaultRoot"
Write-Host "  files: $($stagedFiles.Count) .md staged"
Write-Host ""

if ($stagedFiles.Count -eq 0) {
    Write-Host "[OK] No .md files to check."
    exit 0
}

# helper: has circle number?
function HasCircleNumber($name) {
    foreach ($code in $circleCodes) {
        $c = [char]$code
        if ($name.IndexOf($c, [System.StringComparison]::Ordinal) -ge 0) {
            return $true
        }
    }
    return $false
}

foreach ($file in $stagedFiles) {
    $fullPath = Join-Path $vaultRoot $file
    $fileName = Split-Path $file -Leaf

    # 1: circle numbers => BLOCK  # 圈号检查
    if (HasCircleNumber $fileName) {
        $blockErrors += "[BLOCK] $file -- filename contains circled number, violates No Redundancy"
        continue
    }

    # 2: _staging/ => BLOCK
    if ($file -like '_staging/*') {
        $blockErrors += "[BLOCK] $file -- under _staging/, violates Clear Architecture (no persistent storage in staging)"
        continue
    }

    # 3: empty file => BLOCK  # 空文件检查
    if (-not (Test-Path $fullPath) -or (Get-Item $fullPath).Length -eq 0) {
        $blockErrors += "[BLOCK] $file -- empty file (0 bytes), violates No Redundancy"
        continue
    }

    # 4: frontmatter => BLOCK
    $content = Get-Content $fullPath -Raw -Encoding UTF8
    if ($content -match '^---\s*\n(.+?)\n---') {
        $fm = $matches[1]
        if ($fm -notmatch '(?m)^type:\s*\S') {
            $blockErrors += "[BLOCK] $file -- frontmatter missing 'type', violates Business First"
        }
        if ($fm -notmatch '(?m)^domain:\s*\S') {
            $blockErrors += "[BLOCK] $file -- frontmatter missing 'domain', violates Clear Architecture"
        }
    } else {
        $blockErrors += "[BLOCK] $file -- no frontmatter (--- block)"
    }
}

# 5: MOC changes => WARN
$mocChanged = $stagedFiles | Where-Object { $_ -match 'MOC|moc|知识图谱' }
if ($mocChanged) {
    $warnings += "[WARN] MOC files modified -- verify bidirectional links are updated:"
    foreach ($mf in $mocChanged) {
        $warnings += "       -> $mf"
    }
}

# 6: type:placeholder => WARN
$placeholderFiles = @()
foreach ($file in $stagedFiles) {
    $fullPath = Join-Path $vaultRoot $file
    if (Test-Path $fullPath) {
        $content = Get-Content $fullPath -Raw -Encoding UTF8
        if ($content -match 'type:\s*placeholder') {
            $placeholderFiles += $file
        }
    }
}
if ($placeholderFiles.Count -gt 0) {
    $warnings += "[WARN] type:placeholder files staged -- not valid as knowledge sources:"
    foreach ($pf in $placeholderFiles) {
        $warnings += "       -> $pf"
    }
    $warnings += "       Change status to 'active' and fill content before using as reference."
}

# output
if ($blockErrors.Count -gt 0) {
    Write-Host "[FAIL] $($blockErrors.Count) violations found"
    foreach ($e in $blockErrors) { Write-Host "  $e" }
    Write-Host ""
    if ($warnings.Count -gt 0) {
        Write-Host "[WARN] $($warnings.Count) warnings:"
        foreach ($w in $warnings) { Write-Host "  $w" }
    }
    Write-Host ""
    Write-Host "[RESULT] COMMIT BLOCKED. Fix errors above and retry."
    exit 1
}

if ($warnings.Count -gt 0) {
    Write-Host "[OK] No blocking violations."
    Write-Host "[WARN] $($warnings.Count) warnings:"
    foreach ($w in $warnings) { Write-Host "  $w" }
    Write-Host ""
    Write-Host "[RESULT] COMMIT ALLOWED (warnings only)."
    exit 0
}

Write-Host "[OK] All checks passed. Constitution compliant."
exit 0


# --- ADM 三字段强制检查 (P0-7.1) ---
Write-Host "[Hook] 检查 ADM 三字段..."
$adrFiles = Get-ChildItem "_governance/ADR" -Filter "*.md" -File | Where-Object { $_.Name -ne "_ADR_TEMPLATE.md" }
foreach ($f in $adrFiles) {
    $fc = Get-Content $f.FullName -Raw -Encoding UTF8
    $errors = @()
    if ($fc -notmatch '(?m)^\s*decision\s*:') { $errors += "缺失 'decision'" }
    if ($fc -notmatch '(?m)^\s*alternatives\s*:') { $errors += "缺失 'alternatives'" }
    if ($fc -notmatch '(?m)^\s*consequences\s*:') { $errors += "缺失 'consequences'" }
    if ($errors.Count -gt 0) {
        Write-Host " [FAIL] ADR $($f.Name) 不合规: $($errors -join ', ')" -ForegroundColor Red
        exit 1
    }
}
Write-Host " [PASS] ADM 三字段检查通过" -ForegroundColor Green

# --- 文件名白名单检查 (P0-1.2) ---
Write-Host "[Hook] 检查文件名规范..."
# Reject files with uppercase (except README), spaces, or emoji
$stagedFiles = git diff --cached --name-only --diff-filter=ACM | Where-Object { $_ -match '\.md$' }
foreach ($file in $stagedFiles) {
    $basename = Split-Path $file -Leaf
    if ($basename -ne "README.md" -and $basename -cmatch '[A-Z\s]') {
        Write-Host " [FAIL] 文件名 '$basename' 含有大写字母或空格" -ForegroundColor Red
        exit 1
    }
}
Write-Host " [PASS] 文件名规范检查通过" -ForegroundColor Green

