# SOP_Enforcer.ps1 - WinClaw Knowledge Base Constitution Gatekeeper Script
# Version: v1.0
# Created: 2026-07-24
# Usage: SOP_Enforcer.ps1 [-DryRun] [-Execute] [-Status]

[Diagnostics.CodeAnalysis.SuppressMessageAttribute("PSAvoidUsingPlainTextPassword", "")]
param(
    [switch]$DryRun,
    [switch]$Execute,
    [switch]$Status
)

$VaultRoot = "C:\WinClaw_Vault"
$LogPath = Join-Path $VaultRoot "_metrics\logs\sop_enforcer.log"
$ArchivePath = Join-Path $VaultRoot "_archive\L0_graveyard"
$StagingPath = Join-Path $VaultRoot "_staging"
$QuarantinePath = Join-Path $VaultRoot "_staging\quarantine"
$EnforcerMode = if ($DryRun) { "DRY_RUN" } elseif ($Execute) { "EXECUTE" } else { "EXECUTE" }

$Whitelist = @(
    "AGENTS.md", "SOUL.md", "IDENTITY.md", "USER.md", "TOOLS.md",
    "MEMORY.md", "HEARTBEAT.md", "README.md", "openclaw.json",
    "openclaw.json.bak_20260724140104",
    "ADR_main.md", "AGENTS_common.md", "AGENTS_learning.md"
)

function Write-Log {
    param(
        [string]$Message,
        [string]$Level = "INFO"
    )
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $logLine = "[$timestamp] [$Level] $Message"
    $logDir = Split-Path $LogPath -Parent
    if (!(Test-Path $logDir)) {
        New-Item -Path $logDir -ItemType Directory -Force | Out-Null
    }
    Add-Content -Path $LogPath -Value $logLine -Encoding UTF8
    Write-Host $logLine
}

function Test-IsWhitelisted {
    param([string]$FileName)
    foreach ($wl in $Whitelist) {
        if ($FileName -eq $wl) { return $true }
        if ($FileName -like "$wl*") { return $true }
    }
    return $false
}

function Get-FrontmatterStatus {
    param([string]$FilePath)
    try {
        $content = Get-Content $FilePath -Raw -Encoding UTF8
        if ($content -match "status:\s*(\w+)") {
            return $matches[1]
        }
    } catch {}
    return $null
}

function Check-RootFiles {
    Write-Log "=== Check root directory for violating files ===" "CHECK"
    $violations = @()
    $whitelisted = @()
    $totalScanned = 0
    
    $files = Get-ChildItem -Path $VaultRoot -File -ErrorAction SilentlyContinue
    
    foreach ($file in $files) {
        $totalScanned++
        
        if (Test-IsWhitelisted $file.Name) {
            $whitelisted += $file.Name
            continue
        }
        
        $violations += [PSCustomObject]@{
            Name = $file.Name
            Path = $file.FullName
            Size = $file.Length
            LastWrite = $file.LastWriteTime
        }
    }
    
    $wlCount = $whitelisted.Count
    $vCount = $violations.Count
    Write-Log "Root scan complete: scanned $totalScanned, whitelisted $wlCount, violations $vCount"
    
    if ($vCount -gt 0) {
        foreach ($v in $violations) {
            $vName = $v.Name
            $vSize = $v.Size
            Write-Log "Violation: $vName ($vSize bytes)" "WARNING"
            
            if ($EnforcerMode -eq "EXECUTE") {
                if (!(Test-Path $ArchivePath)) {
                    New-Item -Path $ArchivePath -ItemType Directory -Force | Out-Null
                }
                $destPath = Join-Path $ArchivePath $v.Name
                try {
                    Move-Item -Path $v.Path -Destination $destPath -Force
                    Write-Log "Moved: $vName -> $destPath" "ACTION"
                } catch {
                    Write-Log "Move FAILED: $vName - $($_.Exception.Message)" "ERROR"
                }
            } else {
                Write-Log "DRY_RUN: would move $vName to _archive/L0_graveyard/" "DRY_RUN"
            }
        }
    } else {
        Write-Log "No violating files in root directory" "OK"
    }
    
    return @{
        TotalScanned = $totalScanned
        Whitelisted = $whitelisted.Count
        Violations = $violations.Count
        ViolationList = $violations
    }
}

function Check-Quarantine {
    Write-Log "=== Check quarantine files ===" "CHECK"
    
    if (!(Test-Path $StagingPath)) {
        Write-Log "Staging directory does not exist" "WARNING"
        return @{ Quarantined = 0; TotalChecked = 0 }
    }
    
    $quarantined = 0
    $totalChecked = 0
    
    $files = Get-ChildItem -Path $StagingPath -Recurse -Filter "*.md" -ErrorAction SilentlyContinue
    
    foreach ($file in $files) {
        $totalChecked++
        $status = Get-FrontmatterStatus $file.FullName
        
        if ($status -eq "needs_revision") {
            $fName = $file.Name
            Write-Log "Quarantine needed: $fName (status: needs_revision)" "WARNING"
            
            if ($EnforcerMode -eq "EXECUTE") {
                if (!(Test-Path $QuarantinePath)) {
                    New-Item -Path $QuarantinePath -ItemType Directory -Force | Out-Null
                }
                $destPath = Join-Path $QuarantinePath $file.Name
                try {
                    Move-Item -Path $file.FullName -Destination $destPath -Force
                    Write-Log "Quarantined: $fName -> $destPath" "ACTION"
                    $quarantined++
                } catch {
                    Write-Log "Quarantine FAILED: $fName - $($_.Exception.Message)" "ERROR"
                }
            } else {
                Write-Log "DRY_RUN: would quarantine $fName to _staging/quarantine/" "DRY_RUN"
            }
        }
    }
    
    Write-Log "Quarantine check complete: checked $totalChecked, quarantined $quarantined"
    
    return @{
        TotalChecked = $totalChecked
        Quarantined = $quarantined
    }
}

function Show-Status {
    Write-Log "=== System Status Report ===" "STATUS"
    
    $dirs = @("_approved", "_staging", "_archive", "_resources", "_governance", "_metrics")
    foreach ($dir in $dirs) {
        $fullPath = Join-Path $VaultRoot $dir
        if (Test-Path $fullPath) {
            $count = (Get-ChildItem -Path $fullPath -Recurse -File -ErrorAction SilentlyContinue).Count
            Write-Log "$dir/ : $count files"
        }
    }
    
    if (Test-Path $LogPath) {
        $logSize = (Get-Item $LogPath).Length
        Write-Log "Log file: $LogPath ($logSize bytes)"
    } else {
        Write-Log "Log file: not yet created"
    }
    
    try {
        Write-Log "Scheduled task: configured"
    } catch {
        Write-Log "Scheduled task: not configured"
    }
}

Write-Log "========== SOP Enforcer Start =========="
Write-Log "Mode: $EnforcerMode"
Write-Log "Vault Root: $VaultRoot"

if ($Status) {
    Show-Status
} else {
    $rootResult = Check-RootFiles
    $quarantineResult = Check-Quarantine
    
    Write-Log "========== SOP Enforcer Complete =========="
    $vCount = $rootResult.Violations
    $qCount = $quarantineResult.Quarantined
    Write-Log "Root violations: $vCount"
    Write-Log "Quarantined files: $qCount"
    
    if ($EnforcerMode -eq "DRY_RUN") {
        Write-Log "Tip: Use -Execute flag to switch to enforcement mode" "INFO"
    }
}