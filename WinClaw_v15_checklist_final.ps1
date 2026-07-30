# ===================================================================
# WinClaw_v15_checklist_final.ps1
# ???WinClaw Vault ???????? (v1.5-Final)
# ??????? full_selfcheck.py (227?????) + ?????
# ===================================================================

$ErrorActionPreference = "Continue"

# ========================
# ????
# ========================
$VAULT_ROOT = "C:\WinClaw_Vault"
$REPORT_DIR = "$VAULT_ROOT\_metrics\reports"
$LOG_DIR = "$VAULT_ROOT\_logs"
$PYTHON_CHECK_SCRIPT = "$VAULT_ROOT\tools\full_selfcheck.py"

New-Item -ItemType Directory -Path $LOG_DIR -Force | Out-Null
New-Item -ItemType Directory -Path $REPORT_DIR -Force | Out-Null

function Write-ColorOutput {
    param([string]$Message, [string]$Foreground = "White")
    Write-Host $Message -ForegroundColor $Foreground
}

function Run-PythonCheck {
    if (-not (Test-Path $PYTHON_CHECK_SCRIPT)) {
        Write-ColorOutput "[WARN] full_selfcheck.py not found" Yellow
        return $null
    }
    try {
        $tempJson = "$env:TEMP\selfcheck_$(Get-Date -Format 'yyyyMMdd_HHmmss').json"
        $cmd = "python `"$PYTHON_CHECK_SCRIPT`" --full --output-json `"$tempJson`""
        Invoke-Expression $cmd 2>&1 | Out-Null
        if (Test-Path $tempJson) {
            $result = Get-Content $tempJson -Raw | ConvertFrom-Json
            Remove-Item $tempJson -Force -ErrorAction SilentlyContinue
            return $result
        }
    } catch {
        Write-ColorOutput "[ERROR] full_selfcheck.py execution failed: $_" Red
    }
    return $null
}

function Get-SystemChecks {
    $checks = @()
    $tasks = schtasks /query /tn "WinClaw-*" /fo list 2>$null
    $taskCount = ($tasks | Select-String "TaskName").Count
    $checks += [PSCustomObject]@{
        ID = "SYS-001"; Name = "WinClaw Scheduled Tasks"
        Status = if ($taskCount -ge 10) { "PASS" } else { "WARN" }
        Detail = "$taskCount tasks"
    }
    $procs = Get-Process -Name python* -ErrorAction SilentlyContinue
    $restoreRunning = $false; $watchRunning = $false
    foreach ($p in $procs) {
        $cmd = (Get-WmiObject Win32_Process -Filter "ProcessId=$($p.Id)" -ErrorAction SilentlyContinue).CommandLine
        if ($cmd -match "restore_golden") { $restoreRunning = $true }
        if ($cmd -match "watch_config") { $watchRunning = $true }
    }
    $checks += [PSCustomObject]@{ ID = "SYS-002"; Name = "restore_golden process"; Status = if ($restoreRunning) { "PASS" } else { "WARN" }; Detail = if ($restoreRunning) { "Running" } else { "Not running" } }
    $checks += [PSCustomObject]@{ ID = "SYS-003"; Name = "watch_config process"; Status = if ($watchRunning) { "PASS" } else { "WARN" }; Detail = if ($watchRunning) { "Running" } else { "Not running" } }
    $protectedDirs = @("_governance", "_archive")
    foreach ($d in $protectedDirs) {
        $fullPath = "$VAULT_ROOT\$d"
        if (Test-Path $fullPath) {
            $acl = icacls $fullPath 2>$null | Out-String
            $hasDeny = $acl -match "Everyone:\(W,DC\)" -or $acl -match "Everyone:\(W\)"
            $checks += [PSCustomObject]@{ ID = "SYS-00$(3 + $protectedDirs.IndexOf($d))"; Name = "Directory permission: $d"; Status = if ($hasDeny) { "PASS" } else { "WARN" }; Detail = if ($hasDeny) { "Locked" } else { "Not locked" } }
        } else {
            $checks += [PSCustomObject]@{ ID = "SYS-00$(3 + $protectedDirs.IndexOf($d))"; Name = "Directory permission: $d"; Status = "MISS"; Detail = "Directory not found" }
        }
    }
    $gitStatus = git -C $VAULT_ROOT status --porcelain 2>$null
    $checks += [PSCustomObject]@{ ID = "SYS-006"; Name = "Git workspace clean"; Status = if (-not $gitStatus) { "PASS" } else { "WARN" }; Detail = if (-not $gitStatus) { "Clean" } else { "Has uncommitted changes" } }
    return $checks
}

Write-ColorOutput "`n============================================================" Cyan
Write-ColorOutput "  WinClaw v1.5 Production Readiness Validation" Cyan
Write-ColorOutput "  Time: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" Gray
Write-ColorOutput "============================================================`n" Cyan

Write-ColorOutput "[Step 1/3] Running 227-item check (full_selfcheck.py) ..." Yellow
$pythonResult = Run-PythonCheck
if ($pythonResult) {
    $pyPass = $pythonResult.pass; $pyFail = $pythonResult.fail; $pyWarn = $pythonResult.warn; $pyMiss = $pythonResult.miss; $pyTotal = $pythonResult.total
    Write-ColorOutput "[OK] Python check done: PASS=$pyPass, FAIL=$pyFail, WARN=$pyWarn, MISS=$pyMiss" Green
} else {
    $pyPass = 0; $pyFail = 0; $pyWarn = 0; $pyMiss = 0; $pyTotal = 0
}

Write-ColorOutput "`n[Step 2/3] Running system validation (PowerShell) ..." Yellow
$sysChecks = Get-SystemChecks
$sysPass = ($sysChecks | Where-Object { $_.Status -eq "PASS" }).Count
$sysFail = ($sysChecks | Where-Object { $_.Status -eq "FAIL" }).Count
$sysWarn = ($sysChecks | Where-Object { $_.Status -eq "WARN" }).Count
$sysMiss = ($sysChecks | Where-Object { $_.Status -eq "MISS" }).Count
$sysTotal = $sysChecks.Count
Write-ColorOutput "[OK] System check done: PASS=$sysPass, FAIL=$sysFail, WARN=$sysWarn, MISS=$sysMiss" Green

Write-ColorOutput "`n[Step 3/3] Generating report ..." Yellow
$totalPass = $pyPass + $sysPass; $totalFail = $pyFail + $sysFail; $totalWarn = $pyWarn + $sysWarn; $totalMiss = $pyMiss + $sysMiss; $totalAll = $pyTotal + $sysTotal
$overallRate = if ($totalAll -gt 0) { [math]::Round(($totalPass / $totalAll) * 100, 2) } else { 0 }
$isPassing = ($totalFail -eq 0) -and ($overallRate -ge 80)
$finalStatus = if ($isPassing) { "PASS" } else { "FAIL" }

$timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
$reportContent = @"
# WinClaw Vault Acceptance Report v1.5-Final

**Time**: $timestamp
**Version**: v1.5-Final
**Method**: full_selfcheck.py (227 items) + PowerShell validation

---

## Summary

| Category | Total | PASS | FAIL | WARN | MISS |
|:---|:---:|:---:|:---:|:---:|:---:|
| Python Check | $pyTotal | $pyPass | $pyFail | $pyWarn | $pyMiss |
| System Check | $sysTotal | $sysPass | $sysFail | $sysWarn | $sysMiss |
| **Total** | **$totalAll** | **$totalPass** | **$totalFail** | **$totalWarn** | **$totalMiss** |

- **Pass Rate**: $overallRate%
- **Final Status**: [$finalStatus] $(if($isPassing){"Production Ready"}{"Fix Required"})

---

## [PASS] Items ($totalPass)
$(if($pythonResult -and $pythonResult.results){$pythonResult.results | Where-Object {$_.status -eq "PASS"} | ForEach-Object { "- $($_.id): $($_.name)" }})
$(if($sysChecks){$sysChecks | Where-Object {$_.Status -eq "PASS"} | ForEach-Object { "- $($_.ID): $($_.Name)" }})

## [WARN] Items ($totalWarn)
$(if($pythonResult -and $pythonResult.results){$pythonResult.results | Where-Object {$_.status -eq "WARN"} | ForEach-Object { "- $($_.id): $($_.name) -- $($_.detail)" }})
$(if($sysChecks){$sysChecks | Where-Object {$_.Status -eq "WARN"} | ForEach-Object { "- $($_.ID): $($_.Name) -- $($_.Detail)" }})

## [FAIL] Items ($totalFail)
$(if($pythonResult -and $pythonResult.results){$pythonResult.results | Where-Object {$_.status -eq "FAIL"} | ForEach-Object { "- $($_.id): $($_.name) -- $($_.detail)" }})
$(if($sysChecks){$sysChecks | Where-Object {$_.Status -eq "FAIL"} | ForEach-Object { "- $($_.ID): $($_.Name) -- $($_.Detail)" }})

## [MISS] Items ($totalMiss)
$(if($pythonResult -and $pythonResult.results){$pythonResult.results | Where-Object {$_.status -eq "MISS"} | ForEach-Object { "- $($_.id): $($_.name) -- $($_.detail)" }})
$(if($sysChecks){$sysChecks | Where-Object {$_.Status -eq "MISS"} | ForEach-Object { "- $($_.ID): $($_.Name) -- $($_.Detail)" }})

---

## Recommended Actions

$(if($totalFail -eq 0 -and $overallRate -ge 80){
"[PASS] System is production ready. No urgent fixes needed."
}{
"[FAIL] Priority fixes:
$(if($pythonResult -and $pythonResult.results){$pythonResult.results | Where-Object {$_.status -eq "FAIL"} | ForEach-Object { "1. $($_.name) -- Suggestion: $($_.suggestion)" }})
$(if($sysChecks){$sysChecks | Where-Object {$_.Status -eq "FAIL"} | ForEach-Object { "1. $($_.Name) -- Suggestion: Check configuration or permissions" }})
"})

*Report generated by WinClaw_v15_checklist_final.ps1*
"@

$reportFile = "$REPORT_DIR\acceptance_report_$(Get-Date -Format 'yyyyMMdd_HHmmss').md"
$reportContent | Out-File -FilePath $reportFile -Encoding UTF8
Write-ColorOutput "[OK] Report saved: $reportFile" Green

Write-ColorOutput "`n============================================================" Cyan
Write-ColorOutput "  Validation Summary" Cyan
Write-ColorOutput "  Total: $totalAll" Gray
Write-ColorOutput "  PASS: $totalPass  |  FAIL: $totalFail  |  WARN: $totalWarn  |  MISS: $totalMiss" Gray
Write-ColorOutput "  Pass Rate: $overallRate%" Gray
Write-ColorOutput "  Final Status: [$finalStatus] $(if($isPassing){"Production Ready"}{"Fix Required"})" $(if($isPassing){"Green"}else{"Red"})
Write-ColorOutput "============================================================`n" Cyan

if ($isPassing) { exit 0 } else { exit 1 }
