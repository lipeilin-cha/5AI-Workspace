$files = Get-ChildItem -Path 'C:\WinClaw_Vault' -Filter '*验收终验清单*v13.ps1'
foreach ($f in $files) {
    $content = Get-Content -Path $f.FullName -Raw -Encoding UTF8
    $utf8WithBom = New-Object System.Text.UTF8Encoding $true
    [System.IO.File]::WriteAllText($f.FullName, $content, $utf8WithBom)
    Write-Host "Fixed: $($f.Name)"
}
