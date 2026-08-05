# ============================================================================
# WinClaw Pre-Commit Checks Module
# Version: 1.0
# Purpose: Implements P0 checks for Whitepaper v1.5 compliance
# ============================================================================

$ErrorActionPreference = "Stop"

# PS 5.1: decode native command (git) stdout as UTF-8 so CJK paths
# match exemption patterns (_governance/formal-assets/...). Same fix as
# pre-commit-hook.ps1. (2026-07-31 P1)
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

$VaultRoot = "C:\WinClaw_Vault"
$GracePeriodFile = "$VaultRoot\_governance\grace_period.json"
$AuditLog = "$VaultRoot\_metrics\precommit_audit.log"

# init grace period file
if (-not (Test-Path $GracePeriodFile)) {
    @{} | ConvertTo-Json | Set-Content $GracePeriodFile -Encoding UTF8
}

function Write-P0AuditLog {
    param([string]$Message)
    $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    Add-Content -Path $AuditLog -Value "[$ts] $Message"
}

# ----------------------------------------------------------------------------
# Check 0: Root directory naked file check (WorkSpace Governance v2.0 §3)
# ----------------------------------------------------------------------------
function Test-RootDirectoryNakedFiles {
    param([string[]]$StagedFiles)

    $whitelist = @(
        # Identity files (6)
        "SOUL.md", "AGENTS.md", "IDENTITY.md", "MEMORY.md", "USER.md", "TOOLS.md",
        # Root docs (2)
        "README.md", "CHANGELOG.md",
        # Runtime config (3)
        "openclaw.json", ".env", ".gitignore",
        # Narrative docs (5)
        "HEARTBEAT.md", "EVENTS.md", "MOMENTS.md", "PERSONAS.md", "DREAMS.md"
    )

    $violations = @()
    foreach ($file in $StagedFiles) {
        # Only check root-level files (no directory separator)
        if ($file -match '[\\/]') { continue }
        if ($file -in $whitelist) { continue }
        $violations += $file
    }

    if ($violations.Count -gt 0) {
        Write-Host "" -ForegroundColor Red
        Write-Host "[P0-BLOCK] Root naked file violation (WorkSpace Governance v2.0 §3):" -ForegroundColor Red
        Write-Host "  The following files are staged at root but not in the 21-item whitelist:" -ForegroundColor Red
        foreach ($f in $violations) { Write-Host "    ❌ $f" -ForegroundColor Red }
        Write-Host "  Allowed root files: $($whitelist -join ', ')" -ForegroundColor DarkGray
        Write-Host "  → Move to appropriate subdirectory (tools/ _staging/ _metrics/reports/ etc.)" -ForegroundColor Yellow
        Write-Host "  → See _governance/规则/WinClaw_工作区治理规则_v2.0.md §2-3 for directory map" -ForegroundColor Yellow
        return $false
    }
    return $true
}

# ----------------------------------------------------------------------------
# Check 1: Frontmatter completeness (S2.1.1-1)
# ----------------------------------------------------------------------------
function Test-FrontmatterIntegrity {
    param([string]$FilePath)
    $content = Get-Content $FilePath -Raw -Encoding UTF8
    if ($content -notmatch '(?s)^---\s*(.*?)\s*---') {
        Write-Host "  [FAIL] S2.1.1-1: no frontmatter block" -ForegroundColor Red
        return $false
    }
    $fm = $matches[1]
    $required = @("doc_id", "title", "status", "owner")
    foreach ($key in $required) {
        if ($fm -notmatch "(?m)^$key\s*:") {
            Write-Host "  [FAIL] S2.1.1-1: frontmatter missing '$key'" -ForegroundColor Red
            return $false
        }
    }
    return $true
}

# ----------------------------------------------------------------------------
# Check 2: ID naming convention (S2.1.1-2)
# ----------------------------------------------------------------------------
function Test-IdNamingConvention {
    param([string]$FilePath)
    $fileName = Split-Path $FilePath -Leaf
    if ($fileName -match '^([A-Z]+)_\d{3}\.md$') {
        return $true
    }
    if ($fileName -eq "README.md") {
        return $true
    }
    Write-Host "  [FAIL] S2.1.1-2: filename '$fileName' not TYPE_001.md format" -ForegroundColor Red
    return $false
}

# ----------------------------------------------------------------------------
# Check 3: YAML validity (S2.1.3-2)
# ----------------------------------------------------------------------------
function Test-YamlValidity {
    param([string]$FilePath)
    try {
        $content = Get-Content $FilePath -Raw -Encoding UTF8
        if ($content -match '(?s)^---\s*(.*?)\s*---') {
            $yamlText = $matches[1]
            $lines = $yamlText -split "`n"
            foreach ($line in $lines) {
                if ($line.Trim() -and $line -notmatch '^\s*#' -and $line -notmatch ':' -and $line -notmatch '^-') {
                    Write-Host "  [FAIL] S2.1.3-2: yaml syntax error (no colon): '$line'" -ForegroundColor Red
                    return $false
                }
            }
        }
        return $true
    }
    catch {
        Write-Host "  [FAIL] S2.1.3-2: yaml parse exception: $_" -ForegroundColor Red
        return $false
    }
}

# ----------------------------------------------------------------------------
# Check 4: Trust level (S2.1.3-4)
# ----------------------------------------------------------------------------
function Test-TrustLevel {
    param([string]$FilePath)
    $content = Get-Content $FilePath -Raw -Encoding UTF8
    if ($content -match 'trust_level\s*:\s*(\w+)') {
        $level = $matches[1]
        $validLevels = @("P0", "P1", "P2", "P3", "UNKNOWN")
        if ($level -in $validLevels) {
            return $true
        }
        Write-Host "  [WARN] S2.1.3-4: trust_level '$level' invalid (P0-P3|UNKNOWN)" -ForegroundColor Yellow
        return $true
    }
    Write-Host "  [WARN] S2.1.3-4: no trust_level (grace period)" -ForegroundColor Yellow
    return $true
}

# ----------------------------------------------------------------------------
# Check 5: Grace period (S2.1.3-6)
# ----------------------------------------------------------------------------
function Test-GracePeriod {
    param([string]$FilePath)

    $graceDays = 7
    $relativePath = $FilePath.Replace("$VaultRoot\", "")

    $raw = Get-Content $GracePeriodFile -Raw -Encoding UTF8
    $gpData = $raw | ConvertFrom-Json

    if (-not ($gpData.$relativePath)) {
        $gpData | Add-Member -NotePropertyName $relativePath -NotePropertyValue (Get-Date -Format "yyyy-MM-dd") -Force
        $gpData | ConvertTo-Json -Depth 10 | Set-Content $GracePeriodFile -Encoding UTF8
        Write-Host "  [INFO] new file in grace period: $relativePath" -ForegroundColor Cyan
        return $true
    }

    $firstSeen = [datetime]::Parse($gpData.$relativePath)
    $age = (Get-Date) - $firstSeen

    if ($age.Days -le $graceDays) {
        Write-Host "  [INFO] still in grace period ($($age.Days)/$graceDays days): $relativePath" -ForegroundColor Cyan
        return $true
    }

    Write-Host "  [FAIL] S2.1.3-6: grace period expired ($graceDays days): $relativePath" -ForegroundColor Red
    return $false
}

# ----------------------------------------------------------------------------
# Main Entry for Checks
# ----------------------------------------------------------------------------
function Invoke-ComplianceChecks {
    param([string[]]$StagedFiles)

    $overallResult = $true
    $p0BlockErrors = @()
    $p0Warnings = @()

    # --- Check 0: Root directory naked file (runs first, before per-file checks) ---
    $rootResult = Test-RootDirectoryNakedFiles -StagedFiles $StagedFiles
    if (-not $rootResult) { $overallResult = $false; return $overallResult }

    foreach ($file in $StagedFiles) {
        if ($file -notmatch '\.md$') { continue }
        # Root identity/doc whitelist (SOUL.md/AGENTS.md/IDENTITY.md/MEMORY.md/USER.md/TOOLS.md
        # README.md/CHANGELOG.md etc) — exempt from KB P0 naming/frontmatter checks.
        $rootWhitelist = @("SOUL.md", "AGENTS.md", "IDENTITY.md", "MEMORY.md", "USER.md", "TOOLS.md",
                          "README.md", "CHANGELOG.md", "HEARTBEAT.md", "EVENTS.md", "MOMENTS.md",
                          "PERSONAS.md", "DREAMS.md")
        if ($file -in $rootWhitelist) {
            Write-Host "  -- $file (root whitelist, exempt from KB P0 checks)" -ForegroundColor DarkGray
            continue
        }
        # ADR directory exemption (2026-07-31 fix): _governance/ADR/ follows _ADR_TEMPLATE.md
        # (frontmatter: id/type/domain/status/title/... + filename ADR-YYYY-NNN-slug.md),
        # which conflicts with knowledge-base P0 checks (doc_id/owner + TYPE_001.md format).
        if ($file -like '_governance/ADR/*') {
            Write-Host "  -- $file (ADR spec file, exempt from KB P0 checks)" -ForegroundColor DarkGray
            continue
        }
        # _governance/Constitution.md exemption (2026-08-04): governance core file,
        # filename 'Constitution.md' is historical fact (TYPE_001 rename would break refs);
        # frontmatter checks still apply via Test-FrontmatterIntegrity below.
        if ($file -eq '_governance/Constitution.md') {
            Write-Host "  -- $file (governance core file, exempt from KB P0 naming)" -ForegroundColor DarkGray
            $fullPath = Join-Path $VaultRoot $file
            $fmRes = Test-FrontmatterIntegrity -FilePath $fullPath
            if (-not $fmRes) { $overallResult = $false; $p0BlockErrors += "${file}: frontmatter incomplete" }
            continue
        }
        # _approved/: approved release assets (whitepaper volumes, verified reports),
        # historical CJK filenames are intentional; exempt from KB P0 naming checks.
        if ($file -like '_approved/*') {
            Write-Host "  -- $file (approved assets, exempt from KB P0 checks)" -ForegroundColor DarkGray
            continue
        }
        $fullPath = Join-Path $VaultRoot $file

        # System core files (doc_id: SYS-*): lightweight frontmatter spec approved 2026-07-31
        # (doc_id/status/last_updated only), exempt from KB P0 checks (doc_id/owner + TYPE_001.md).
        $sysContent = Get-Content $fullPath -Raw -Encoding UTF8
        if ($sysContent -match '(?m)^doc_id:\s*SYS-') {
            Write-Host "  -- $file (SYS core file, exempt from KB P0 checks)" -ForegroundColor DarkGray
            continue
        }
        # .githooks/ directory: hook mechanism files (pre-commit + ps1 + README),
        # not knowledge base; exempt from KB P0 checks.
        if ($file -like '.githooks/*') {
            Write-Host "  -- $file (.githooks/ hook dir, exempt from KB P0 checks)" -ForegroundColor DarkGray
            continue
        }
        # _governance/specs/ + _governance/whitepaper-mgmt/: governance design docs and
        # release asset packages (MANIFEST-managed), not KB files; exempt from KB P0 checks.
        # NOTE: CJK dir name built from codepoints (正式资产 = 6B63 5F0F 8D44 4EA7) to
        # survive PS 5.1 GBK misdecode of BOM-less UTF-8 scripts.
        # 2026-08-04: 正式资产/ 已迁至 白皮书管理/（767D 76AE 4E66 7BA1 7406），同步更新豁免。
        $formalAssets = [string][char]0x6B63 + [char]0x5F0F + [char]0x8D44 + [char]0x4EA7
        $whitepaperMgmt = [string][char]0x767D + [char]0x76AE + [char]0x4E66 + [char]0x7BA1 + [char]0x7406
        # 2026-08-05 (批5a 三分法归位): 02_过时=8FC7 65F6, 03_暂未使用=6682 672A 4F7F 7528
        $guoShi = [string][char]0x8FC7 + [char]0x65F6
        $zanWeiShiYong = [string][char]0x6682 + [char]0x672A + [char]0x4F7F + [char]0x7528
        if ($file -like '_governance/specs/*' -or $file -like "_governance/$formalAssets/*" -or $file -like "_governance/$whitepaperMgmt/*" -or $file -like '_governance/03_暂未使用/verification/*' -or $file -like "_governance/02_$guoShi/*" -or $file -like "_governance/03_$zanWeiShiYong/*") {
            Write-Host "  -- $file (governance archive/draft zone, exempt from KB P0 checks)" -ForegroundColor DarkGray
            continue
        }
        # 2026-08-05 (批4 白皮书迁入治理层后新增豁免): _governance/ 治理区其余文件
        # （规则/技术债/01_在用/02_过时/03_暂未使用/根级治理文档）+ 其他工作文件：
        # 治理与方案类文档，历史中文名与 KB TYPE_001 格式不同（重命名会断引用），
        # 豁免命名检查；保留 frontmatter/yaml 检查（同 Constitution.md 模式）。
        # CJK codepoint: 其他工作文件=5176 4ED6 5DE5 4F5C 6587 4EF6
        $govQiTaGongZuo = [string][char]0x5176 + [char]0x4ED6 + [char]0x5DE5 + [char]0x4F5C + [char]0x6587 + [char]0x4EF6
        # cross_index/ technical index zone (registry/MOC/audit reports): machine-maintained,
        # historical filenames (MOC-ROOT.md, FINAL_AUDIT_REPORT.md) not TYPE_001; exempt naming only.
        if ($file -like 'cross_index/*') {
            Write-Host "  -- $file (cross_index technical zone, exempt from KB P0 naming, content checks apply)" -ForegroundColor DarkGray
            $fullPath = Join-Path $VaultRoot $file
            $fmRes = Test-FrontmatterIntegrity -FilePath $fullPath
            if (-not $fmRes) { $overallResult = $false; $p0BlockErrors += "${file}: frontmatter incomplete" }
            $yamlRes = Test-YamlValidity -FilePath $fullPath
            if (-not $yamlRes) { $overallResult = $false; $p0BlockErrors += "${file}: yaml syntax error" }
            continue
        }
        if ($file -like '_governance/*' -or $file -like "$govQiTaGongZuo/*") {
            Write-Host "  -- $file (governance zone, exempt from KB P0 naming, content checks apply)" -ForegroundColor DarkGray
            $fullPath = Join-Path $VaultRoot $file
            $fmRes = Test-FrontmatterIntegrity -FilePath $fullPath
            if (-not $fmRes) { $overallResult = $false; $p0BlockErrors += "${file}: frontmatter incomplete" }
            $yamlRes = Test-YamlValidity -FilePath $fullPath
            if (-not $yamlRes) { $overallResult = $false; $p0BlockErrors += "${file}: yaml syntax error" }
            continue
        }

        Write-Host "  -- $file" -ForegroundColor Gray

        $gpResult = Test-GracePeriod -FilePath $fullPath
        if (-not $gpResult) { $overallResult = $false; $p0BlockErrors += "${file}: grace period expired"; continue }

        $idResult = Test-IdNamingConvention -FilePath $fullPath
        if (-not $idResult) { $overallResult = $false; $p0BlockErrors += "${file}: naming violation"; continue }

        $fmResult = Test-FrontmatterIntegrity -FilePath $fullPath
        if (-not $fmResult) { $overallResult = $false; $p0BlockErrors += "${file}: frontmatter incomplete"; continue }

        $yamlResult = Test-YamlValidity -FilePath $fullPath
        if (-not $yamlResult) { $overallResult = $false; $p0BlockErrors += "${file}: yaml syntax error"; continue }

        $tlResult = Test-TrustLevel -FilePath $fullPath
        if (-not $tlResult) { $p0Warnings += "${file}: trust level issue" }

        Write-Host "  [PASS] $file" -ForegroundColor Green
    }

    if ($p0Warnings.Count -gt 0) {
        Write-Host "`n[P0-WARN] $($p0Warnings.Count) warnings:" -ForegroundColor Yellow
        foreach ($w in $p0Warnings) { Write-Host "  $w" }
    }

    if ($p0BlockErrors.Count -gt 0) {
        Write-Host "`n[P0-FAIL] $($p0BlockErrors.Count) violations:" -ForegroundColor Red
        foreach ($e in $p0BlockErrors) { Write-Host "  [BLOCK] $e" }
    }

    return $overallResult
}
