# WinClaw Health Probe - v1.3
# 最小可用版本：检查系统健康状态并记录日志
param([string]$LogPath = "$env:USERPROFILE\WinClaw_logs\health_probe.out.log")

# 创建日志目录
$logDir = Split-Path $LogPath -Parent
if (-not (Test-Path $logDir)) { New-Item -ItemType Directory -Force -Path $logDir | Out-Null }

$timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
$winclawHome = $env:WINCLAW_HOME
$status = "OK"
$checks = @()

# 检查 1: openclaw.json 存在性
$openclawJson = "$env:APPDATA\winclaw\.openclaw\openclaw.json"
if (Test-Path $openclawJson) {
    $checks += "openclaw.json: OK"
} else {
    $checks += "openclaw.json: MISSING"
    $status = "WARN"
}

# 检查 2: _approved 目录存在性
if (Test-Path "$winclawHome\_approved") {
    $checks += "_approved/: OK"
    $approvedCount = (Get-ChildItem "$winclawHome\_approved" -Recurse -File).Count
    $checks += "  -> $approvedCount files"
} else {
    $checks += "_approved/: MISSING"
    $status = "ERROR"
}

# 检查 3: _staging 目录存在性
if (Test-Path "$winclawHome\_staging") {
    $checks += "_staging/: OK"
} else {
    $checks += "_staging/: MISSING"
}

# 输出日志
$logEntry = "[$timestamp] HealthProbe [$status] - $($checks -join '; ')"
Add-Content -Path $LogPath -Value $logEntry

Write-Output $logEntry
exit 0