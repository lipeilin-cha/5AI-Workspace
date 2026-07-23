# SOP_Enforcer.ps1 - WinClaw v1.2 简化门禁
$graveyard = "_archive/L0_graveyard"
Get-ChildItem "_staging" -Filter "*.md" -Recurse | ForEach-Object {
    $content = Get-Content $_.FullName -Raw
    # 规则1：缺M1头直接移入墓地
    if ($content -notmatch "^---\s*`n[\s\S]*?\n---\s*`n") {
        Write-Host "🚫 拦截（缺M1头）: $($_.Name)" -ForegroundColor Red
        Move-Item $_.FullName $graveyard -Force
    }
}
