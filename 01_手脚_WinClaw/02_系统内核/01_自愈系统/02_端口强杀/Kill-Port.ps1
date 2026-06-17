param([int]$Port = 18789)
Write-Host "💀 强制清理端口 $Port..." -ForegroundColor Red
Stop-Process -Name "WinClaw" -Force -ErrorAction SilentlyContinue
$pidList = (Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue).OwningProcess
foreach ($p in $pidList) { Stop-Process -Id $p -Force -ErrorAction SilentlyContinue }
Start-Sleep 2