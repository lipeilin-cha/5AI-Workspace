# ============================================================
# WinClaw ?????? (???)
# ?? Get-ScheduledTask ??????
# ============================================================

$VAULT = "C:\WinClaw_Vault"
Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "  WinClaw ??????" -ForegroundColor Cyan
Write-Host "  ??: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" -ForegroundColor Gray
Write-Host "============================================================`n" -ForegroundColor Cyan

$results = @()

# 1. ???? (?? Get-ScheduledTask)
$tasks = Get-ScheduledTask -TaskName "WinClaw-*" -ErrorAction SilentlyContinue
$taskCount = $tasks.Count
$status = if ($taskCount -ge 6) { "PASS" } else { "WARN" }
$results += [PSCustomObject]@{ ID="SYS-01"; Name="WinClaw ????"; Status=$status; Detail="$taskCount ???" }
Write-Host "[SYS-01] ????: $taskCount ?" -ForegroundColor $(if($status -eq "PASS"){"Green"}else{"Yellow"})

# 2. restore_golden ??
$procs = Get-Process -Name python* -ErrorAction SilentlyContinue
$restoreRunning = $false
foreach ($p in $procs) {
    $cmd = (Get-WmiObject Win32_Process -Filter "ProcessId=$($p.Id)" -ErrorAction SilentlyContinue).CommandLine
    if ($cmd -match "restore_golden") { $restoreRunning = $true; break }
}
$status = if ($restoreRunning) { "PASS" } else { "FAIL" }
$results += [PSCustomObject]@{ ID="SYS-02"; Name="restore_golden ??"; Status=$status; Detail=if($restoreRunning){"???"}else{"???"} }
Write-Host "[SYS-02] restore_golden: $(if($restoreRunning){'???'}else{'???'})" -ForegroundColor $(if($status -eq "PASS"){"Green"}else{"Red"})

# 3. watch_config ??
$watchRunning = $false
foreach ($p in $procs) {
    $cmd = (Get-WmiObject Win32_Process -Filter "ProcessId=$($p.Id)" -ErrorAction SilentlyContinue).CommandLine
    if ($cmd -match "watch_config") { $watchRunning = $true; break }
}
$status = if ($watchRunning) { "PASS" } else { "FAIL" }
$results += [PSCustomObject]@{ ID="SYS-03"; Name="watch_config ??"; Status=$status; Detail=if($watchRunning){"???"}else{"???"} }
Write-Host "[SYS-03] watch_config: $(if($watchRunning){'???'}else{'???'})" -ForegroundColor $(if($status -eq "PASS"){"Green"}else{"Red"})

# 4. ????
$protectedDirs = @("_governance", "_archive")
foreach ($d in $protectedDirs) {
    $path = "$VAULT\$d"
    if (Test-Path $path) {
        $acl = icacls $path 2>$null | Out-String
        $locked = $acl -match "Everyone:\(W,DC\)" -or $acl -match "Everyone:\(W\)"
        $status = if ($locked) { "PASS" } else { "WARN" }
        $results += [PSCustomObject]@{ ID="SYS-04_$d"; Name="????: $d"; Status=$status; Detail=if($locked){"???"}else{"???"} }
        Write-Host "[SYS-04] $d ??: $(if($locked){'???'}else{'???'})" -ForegroundColor $(if($status -eq "PASS"){"Green"}else{"Yellow"})
    } else {
        $results += [PSCustomObject]@{ ID="SYS-04_$d"; Name="????: $d"; Status="MISS"; Detail="?????" }
        Write-Host "[SYS-04] $d ??: ???" -ForegroundColor Red
    }
}

# 5. Git ???
$gitStatus = git -C $VAULT status --porcelain 2>$null
$status = if (-not $gitStatus) { "PASS" } else { "WARN" }
$results += [PSCustomObject]@{ ID="SYS-05"; Name="Git ???"; Status=$status; Detail=if(-not $gitStatus){"??"}else{"??????"} }
Write-Host "[SYS-05] Git ???: $(if(-not $gitStatus){'??'}else{'???'})" -ForegroundColor $(if($status -eq "PASS"){"Green"}else{"Yellow"})
if ($gitStatus) { $gitStatus | ForEach-Object { Write-Host "    $_" -ForegroundColor Gray } }

# 6. ????
$coreScripts = @("health_probe.py", "restore_golden.py", "watch_config.py", "safety_check.py", "auto_fix_p0.py")
Write-Host "`n[SYS-06] ????:"
foreach ($s in $coreScripts) {
    $exists = Test-Path "$VAULT\tools\$s"
    $status = if ($exists) { "PASS" } else { "MISS" }
    $results += [PSCustomObject]@{ ID="SYS-06_$s"; Name="??: $s"; Status=$status; Detail=if($exists){"??"}else{"??"} }
    Write-Host "    $s : $(if($exists){'??'}else{'??'})" -ForegroundColor $(if($exists){"Green"}else{"Red"})
}

# ??
$passCount = ($results | Where-Object { $_.Status -eq "PASS" }).Count
$failCount = ($results | Where-Object { $_.Status -eq "FAIL" }).Count
$warnCount = ($results | Where-Object { $_.Status -eq "WARN" }).Count
$missCount = ($results | Where-Object { $_.Status -eq "MISS" }).Count
$total = $results.Count
$rate = [math]::Round($passCount / $total * 100, 2)

Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "  ??????" -ForegroundColor Cyan
Write-Host "  ??: $total  ??: $passCount  ??: $failCount  ??: $warnCount  ??: $missCount" -ForegroundColor Gray
Write-Host "  ???: $rate%" -ForegroundColor $(if($rate -ge 80){"Green"}else{"Yellow"})

# ????
$reportDir = "$VAULT\_metrics\reports"
New-Item -ItemType Directory -Force -Path $reportDir | Out-Null
$reportPath = "$reportDir\system_check_$(Get-Date -Format 'yyyyMMdd_HHmmss').md"
$reportLines = @(
    "# WinClaw ????????",
    "",
    "**??**: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')",
    "",
    "## ??",
    "",
    "| ?? | ?? |",
    "|:---|:---:|",
    "| ???? | $total |",
    "| ?? | $passCount |",
    "| ?? | $failCount |",
    "| ?? | $warnCount |",
    "| ?? | $missCount |",
    "| ??? | $rate% |",
    "",
    "## ????",
    "",
    "| ID | ??? | ?? | ?? |",
    "|:---|:---|:---:|:---|"
)
foreach ($r in $results) {
    $reportLines += "| $($r.ID) | $($r.Name) | $($r.Status) | $($r.Detail) |"
}
$reportLines += ""
$reportLines += "---"
$reportLines += "*??? WinClaw_SimpleCheck.ps1 (???) ??*"
$reportLines -join "`n" | Out-File -FilePath $reportPath -Encoding UTF8

Write-Host "`n[OK] ?????: $reportPath" -ForegroundColor Green
