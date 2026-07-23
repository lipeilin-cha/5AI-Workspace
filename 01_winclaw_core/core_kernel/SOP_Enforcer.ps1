# SOP_Enforcer.ps1
# WinClaw v1.2 门禁脚本
param(\="_staging")

\Continue = "SilentlyContinue"
\ = "_archive/L0_graveyard"

Get-ChildItem -Path \ -Filter "*.md" -Recurse | ForEach-Object {
    $file = \
    $content = Get-Content \.FullName -Raw
    
    # 规则1：必须有 M1 头 (--- ... ---)
    if (\ -notmatch "^---\s*
[\s\S]*?\n---\s*
") {
        Write-Host "  🚫 拦截（缺M1头）: \" -ForegroundColor Red
        Move-Item \.FullName \ -Force
    }
    # 规则2：文件名不能含非法关键词
    elseif (\.Name -match "副本|临时|test|~") {
        Write-Host "  🚫 拦截（文件名违规）: \" -ForegroundColor Red
        Move-Item \.FullName \ -Force
    }
}
