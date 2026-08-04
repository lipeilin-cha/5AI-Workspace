# openclaw_safe.ps1 - CLI write-protection wrapper (PIR-20260804-01 Measure C)
# Blocks CLI write commands while Gateway is running. See Constitution 4.4.
# Usage: openclaw_safe status | openclaw_safe memory index --force
$ErrorActionPreference = "Continue"

# Read-only command prefixes (pass through)
$READONLY_PREFIXES = @(
    'status', 'search', '--help', '-h', 'list', 'version',
    'memory search', 'memory status', 'memory list',
    'config get', 'config validate', 'doctor --dry-run',
    'gateway status', 'gateway config'
)

# Write command patterns (blocked)
$WRITE_PATTERNS = @(
    'doctor', 'migrate', 'index', 'agents add', 'agents remove',
    'config set', 'config patch', 'config apply', 'config write',
    'gateway restart', 'gateway stop', 'gateway update',
    'memory index', 'memory rebuild', 'memory reset'
)

$cmdLine = $args -join ' '

if ([string]::IsNullOrWhiteSpace($cmdLine)) {
    Write-Warning "openclaw_safe: no command provided."
    exit 2
}

$isReadonly = $false
foreach ($p in $READONLY_PREFIXES) {
    if ($cmdLine.TrimStart().StartsWith($p, [System.StringComparison]::OrdinalIgnoreCase)) {
        $isReadonly = $true
        break
    }
}

if ($isReadonly) {
    & openclaw $args
    exit $LASTEXITCODE
}

$isWrite = $false
foreach ($p in $WRITE_PATTERNS) {
    if ($cmdLine -match [regex]::Escape($p)) {
        $isWrite = $true
        break
    }
}

if ($isWrite) {
    $gw = Get-Process -Name "WinClaw" -ErrorAction SilentlyContinue
    if ($gw) {
        Write-Warning ("BLOCKED: Gateway (WinClaw) is running, CLI write command refused: " + $cmdLine)
        Write-Warning "See Constitution 4.4 (runtime config freeze). Stop Gateway first."
        exit 1
    }
}

& openclaw $args
exit $LASTEXITCODE
