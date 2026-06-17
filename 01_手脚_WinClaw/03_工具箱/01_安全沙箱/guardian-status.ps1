# Guardian 健康面板 - 纯 PowerShell，双击即运行
#Requires -Version 5
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

# ── 路径 ──
$ROOT = Join-Path $env:APPDATA "winclaw\.openclaw"
$TARGET = Join-Path $ROOT "openclaw.json"
$GOLDEN = Join-Path $ROOT "openclaw.golden.json"
$LOG = Join-Path $ROOT "guardian.log"
$BKDIR = Join-Path $ROOT "backups"

# ── 工具函数 ──
function Test-JsonFile {
    param($Path)
    try {
        $null = Get-Content $Path -Raw -ErrorAction Stop | ConvertFrom-Json -ErrorAction Stop
        return $true
    } catch { return $false }
}

function Get-LastRestoreLine {
    if (-not (Test-Path $LOG)) { return $null }
    $lines = Select-String -Path $LOG -Pattern "原子还原成功|还原成功|restored|Restored" -ErrorAction SilentlyContinue
    if ($lines) { return $lines[-1] }
    return $null
}

function Get-LastLogLine {
    if (-not (Test-Path $LOG)) { return "(无日志)" }
    try {
        $content = Get-Content $LOG -ErrorAction SilentlyContinue
        if ($content) { return $content[-1] }
    } catch {}
    return "(无日志)"
}

function ColorPrint {
    param($Text, $Color = "White")
    Write-Host $Text -ForegroundColor $Color
}

# ── 0. Header ──
$now = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
ColorPrint "`n================================================" -ForegroundColor Cyan
ColorPrint "       OpenClaw Guardian · 健康面板" -ForegroundColor Cyan
ColorPrint "       @ $now" -ForegroundColor DarkGray
ColorPrint "================================================" -ForegroundColor Cyan

# ── 1. Guardian 进程 ──
ColorPrint "`n[1/5] Guardian 进程状态" -ForegroundColor Yellow
$found = $false
$pidStr = ""

# 方法1: 按命令行关键字
$procs = Get-CimInstance Win32_Process -Filter "Name = 'python.exe'" -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*openclaw_guardian*" -or $_.CommandLine -like "*openclaw_guardian" }

if ($procs) {
    $found = $true
    $pids = $procs | Select-Object -ExpandProperty ProcessId -Unique
    $pidStr = $pids -join ","
    ColorPrint "  运行中: PID=$pidStr" -ForegroundColor Green
} else {
    ColorPrint "  未检测到 Guardian 进程" -ForegroundColor Red
}

# ── 2. 关键文件 ──
ColorPrint "`n[2/5] 关键文件" -ForegroundColor Yellow
$files = @(
    @{Name="openclaw.json"; Path=$TARGET},
    @{Name="openclaw.golden.json"; Path=$GOLDEN},
    @{Name="guardian.log"; Path=$LOG}
)
foreach ($f in $files) {
    if (Test-Path $f.Path) {
        $size = (Get-Item $f.Path).Length
        ColorPrint "  ✔ $($f.Name) 存在 ($([math]::Round($size/1KB,1)) KB)" -ForegroundColor Green
    } else {
        ColorPrint "  ✘ $($f.Name) 缺失" -ForegroundColor Red
    }
}

# ── 3. JSON 合法性 ──
ColorPrint "`n[3/5] JSON 合法性" -ForegroundColor Yellow
foreach ($f in @(
    @{Name="openclaw.json"; Path=$TARGET},
    @{Name="openclaw.golden.json"; Path=$GOLDEN}
)) {
    if (Test-Path $f.Path) {
        if (Test-JsonFile $f.Path) {
            ColorPrint "  ✔ $($f.Name) 合法" -ForegroundColor Green
        } else {
            ColorPrint "  ✘ $($f.Name) 非法" -ForegroundColor Red
        }
    }
}

# ── 4. 关键字段快照 ──
ColorPrint "`n[4/5] 关键字段快照" -ForegroundColor Yellow
$sigOK = $true

if ((Test-Path $TARGET) -and (Test-JsonFile $TARGET)) {
    try {
        $conf = Get-Content $TARGET -Raw | ConvertFrom-Json

        # gateway.port
        $port = if ($conf.gateway -and $conf.gateway.port) { $conf.gateway.port } else { $null }
        if ($port) {
            ColorPrint "  ✔ gateway.port = $port" -ForegroundColor Green
        } else {
            ColorPrint "  ✘ gateway.port 缺失" -ForegroundColor Red
            $sigOK = $false
        }

        # tools.exec.security
        $sec = if ($conf.tools -and $conf.tools.exec -and $conf.tools.exec.security) { $conf.tools.exec.security } else { $null }
        if ($sec -eq "restricted") {
            ColorPrint "  ✔ tools.exec.security = restricted" -ForegroundColor Green
        } elseif ($sec) {
            ColorPrint "  ✘ tools.exec.security = $sec (期望 restricted)" -ForegroundColor Red
            $sigOK = $false
        } else {
            ColorPrint "  ✘ tools.exec.security 缺失" -ForegroundColor Red
            $sigOK = $false
        }

        # tavily.enabled
        $tav = if ($conf.tavily -and ($conf.tavily.enabled -eq $true)) { $true } else { $false }
        if ($tav) {
            ColorPrint "  ✔ tavily.enabled = true" -ForegroundColor Green
        } else {
            ColorPrint "  ✘ tavily.enabled 不为 true" -ForegroundColor Red
            $sigOK = $false
        }

        # providers count
        $pc = 0
        if ($conf.models -and $conf.models.providers) {
            $pc = ($conf.models.providers.PSObject.Properties.Count)
        }
        if ($pc -ge 6) {
            ColorPrint "  ✔ providers 数量 = $pc" -ForegroundColor Green
        } elseif ($pc -gt 0) {
            ColorPrint "  ✘ providers 数量 = $pc (期望 >=6)" -ForegroundColor Red
            $sigOK = $false
        } else {
            ColorPrint "  ✘ providers 数量 = 0" -ForegroundColor Red
            $sigOK = $false
        }

    } catch {
        ColorPrint "  解析失败: $($_.Exception.Message)" -ForegroundColor Red
        $sigOK = $false
    }
} else {
    ColorPrint "  无法加载 openclaw.json" -ForegroundColor Red
    $sigOK = $false
}

# ── 5. 还原日志 ──
ColorPrint "`n[5/5] 还原记录" -ForegroundColor Yellow
$lr = Get-LastRestoreLine
if ($lr) {
    ColorPrint "  上次还原: $($lr.Line.Trim())" -ForegroundColor Yellow
} else {
    ColorPrint "  未检测到还原记录（可能一直稳定）" -ForegroundColor DarkGray
}

ColorPrint "`n  最新日志行: $(Get-LastLogLine)" -ForegroundColor DarkGray

# ── 6. 结论 ──
ColorPrint "`n================================================" -ForegroundColor Cyan
ColorPrint "             结 论" -ForegroundColor Yellow

if (-not $found) {
    ColorPrint "  ⚠ 保护状态: Guardian 未运行（配置可能裸奔）" -ForegroundColor Red
} elseif (-not $sigOK) {
    ColorPrint "  ⚠ 保护状态: Guardian 在跑，但配置存在异常" -ForegroundColor Yellow
} else {
    ColorPrint "  ✅ 保护状态: 正常（Guardian 运行中 + 字段符合预期）" -ForegroundColor Green
}

ColorPrint "================================================" -ForegroundColor Cyan
ColorPrint "`n  golden 升级: uv run python D:\5AI-Workspace\tools\openclaw_guardian.py --bump-golden" -ForegroundColor DarkGray
ColorPrint "`n  按任意键关闭..." -ForegroundColor DarkGray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
