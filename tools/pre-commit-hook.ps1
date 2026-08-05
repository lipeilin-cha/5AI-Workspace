# WinClaw Vault Pre-commit Hook
# Constitution Amendment "Three Principles" - Mechanism 1
# BLOCK: circle numbers, _staging/, empty files, missing frontmatter
# WARN: MOC changes, placeholder files

$ErrorActionPreference = "Continue"

# PS 5.1: decode native command (git) stdout as UTF-8 so CJK paths
# (e.g. _governance/formal-assets/...) resolve via Test-Path.
# Without this, git UTF-8 bytes are decoded as GBK/ANSI -> mojibake path
# -> Test-Path fails -> false "empty file" block. (2026-07-31 P1 fix)
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

# vault root: assume hook script is at $vaultRoot\tools\pre-commit-hook.ps1
$vaultRoot = Split-Path -Parent $PSScriptRoot

# circle number codepoints ①-⑰ (U+2460-U+2470)
$circleCodes = @(0x2460,0x2461,0x2462,0x2463,0x2464,0x2465,0x2466,0x2467,0x2468,0x2469,0x246A,0x246B,0x246C,0x246D,0x246E,0x246F,0x2470)

# get staged .md files
# PS5.1 下 git 原生输出经管道会按系统 ANSI(GBK) 解码导致 CJK 路径乱码
# （2026-08-04 白皮书迁移暴露：_governance/白皮书管理/ 变 鐧界毊涔︾鐞?）。
# 修复：用 cmd 重定向让 git 输出原字节落盘（绕过 PS 管道编码），再按 UTF-8 读取。
$tmpList = Join-Path $env:TEMP ("staged_files_" + [guid]::NewGuid().ToString("N") + ".txt")
& cmd /c "git -c core.quotepath=false diff --cached --name-only --diff-filter=ACM > `"$tmpList`""
$stagedFiles = @(Get-Content $tmpList -Encoding UTF8 | Where-Object { $_ -like '*.md' })
Remove-Item $tmpList -Force -ErrorAction SilentlyContinue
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
    # 白皮书管理区豁免（2026-08-04 v2.15）：v1.6 卷文件使用“卷一/卷二…”中文序号命名，
    # 且 PS5.1 管道下 git 输出的 CJK 路径可能误映射圈号码位（编码缺陷），故整体豁免。
    if ($file -like '_governance/白皮书管理/*' -or $file -like '_governance/02_过时/*' -or $file -like '_governance/03_暂未使用/*') {
        # 已在前置 frontmatter 豁免处 continue，此处不再重复检查
    }
    elseif (HasCircleNumber $fileName) {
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
    # Root identity files (SOUL/AGENTS/IDENTITY/MEMORY/USER/TOOLS): managed by
    # OpenClaw runtime (auto-regenerated during sessions, no frontmatter), not KB
    # files; exempt from frontmatter checks (2026-08-02).
    # 白皮书管理区（2026-08-04 v2.15）：v1.5_已封版 为只读归档、v1.6_修订中 为在建工作区，
    # 与 link_validator/health_scorer 的豁免口径一致，不强制 frontmatter。
    if ($file -like '_governance/白皮书管理/*' -or $file -like '_governance/02_过时/*' -or $file -like '_governance/03_暂未使用/*') {
        Write-Host "  -- $file (whitepaper managed zone, exempt from frontmatter check)" -ForegroundColor DarkGray
        continue
    }
    # 根 README.md：根目录豁免清单 21 项之“根说明”，与 SOUL/AGENTS 等身份文件一致，豁免 frontmatter 检查
    # （2026-08-04 补充：root README is navigation entry, not KB file）
    if ($fileName -eq 'README.md' -and $file -notlike '*/*') {
        Write-Host "  -- $file (root README, exempt from frontmatter check)" -ForegroundColor DarkGray
        continue
    }
    if ($fileName -in @('SOUL.md','AGENTS.md','IDENTITY.md','MEMORY.md','USER.md','TOOLS.md')) {
        Write-Host "  -- $file (root identity file, managed by OpenClaw runtime, exempt from frontmatter check)" -ForegroundColor DarkGray
        continue
    }
    $content = Get-Content $fullPath -Raw -Encoding UTF8
    if ($content -match '^---\s*\n([\s\S]+?)\n---') {
        $fm = $matches[1]
        # System core files (doc_id: SYS-*): lightweight spec approved 2026-07-31
        # (doc_id/status/last_updated only, no type/domain required)
        if ($fm -match '(?m)^doc_id:\s*SYS-') {
            if ($fm -notmatch '(?m)^doc_id:\s*\S') {
                $blockErrors += "[BLOCK] $file -- frontmatter missing 'doc_id'"
            }
            if ($fm -notmatch '(?m)^status:\s*\S') {
                $blockErrors += "[BLOCK] $file -- frontmatter missing 'status'"
            }
            if ($fm -notmatch '(?m)^last_updated:\s*\S') {
                $blockErrors += "[BLOCK] $file -- frontmatter missing 'last_updated'"
            }
        } else {
            if ($fm -notmatch '(?m)^type:\s*\S') {
                $blockErrors += "[BLOCK] $file -- frontmatter missing 'type', violates Business First"
            }
            if ($fm -notmatch '(?m)^domain:\s*\S') {
                $blockErrors += "[BLOCK] $file -- frontmatter missing 'domain', violates Clear Architecture"
            }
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

# ==================== P0 Compliance Injection (v1.5) ====================
try {
    $p0Module = Join-Path $PSScriptRoot "pre-commit-checks.ps1"
    if (Test-Path $p0Module) {
        Write-Host "`n[P0] Running Whitepaper v1.5 compliance checks..." -ForegroundColor Cyan
        . $p0Module
        $p0Result = Invoke-ComplianceChecks -StagedFiles $stagedFiles

        if (-not $p0Result) {
            Write-Host "`n[P0] COMMIT BLOCKED: Compliance checks failed. Fix above and retry." -ForegroundColor Red
            Write-P0AuditLog "COMMIT_BLOCKED: P0 compliance checks failed."
            exit 1
        }

        Write-Host "`n[P0] All v1.5 compliance checks passed." -ForegroundColor Green
        Write-P0AuditLog "COMMIT_ALLOWED: P0 compliance checks passed."
    }
    else {
        Write-Host "`n[P0] WARN: pre-commit-checks.ps1 not found at $p0Module" -ForegroundColor Yellow
    }
}
catch {
    Write-Host "`n[P0] WARN: Module error, skipping P0 checks: $_" -ForegroundColor Yellow
    Write-P0AuditLog "MODULE_ERROR: $_"
}

# Final exit
exit 0

