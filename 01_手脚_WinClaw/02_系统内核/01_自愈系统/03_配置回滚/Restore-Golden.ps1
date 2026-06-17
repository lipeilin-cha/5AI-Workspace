$src = "D:\5AI-Workspace\_备份恢复\openclaw.golden.json"
$dst = "$env:APPDATA\winclaw\.openclaw\openclaw.json"
Copy-Item $src $dst -Force
Write-Host "✅ 已从黄金镜像恢复配置" -ForegroundColor Green