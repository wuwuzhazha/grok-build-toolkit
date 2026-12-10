param(
  [string]$GrokBuildApp = "D:\Grok Build\resources\app",
  [string]$UserData = "$env:APPDATA\Cursor",
  [switch]$NoRestart,
  [switch]$DryRun
)
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
if (-not $root) { $root = $PSScriptRoot }
$src = Join-Path $root "src"

function Assert-Python {
  $py = Get-Command python -ErrorAction SilentlyContinue
  if (-not $py) {
    Write-Host "ERROR: 需要 python（3.8+）在 PATH 中。安装后重试。" -ForegroundColor Red
    exit 2
  }
}
Assert-Python

$mode = if ($DryRun) { "DRY-RUN" } else { "APPLY" }
Write-Host "[grok-zh] mode=$mode app=$GrokBuildApp userData=$UserData"

# 1) locate running Cursor processes; stop them if applying
if (-not $DryRun -and -not $NoRestart) {
  $procs = Get-Process Cursor -ErrorAction SilentlyContinue
  if ($procs) {
    Write-Host "[grok-zh] closing Cursor ($($procs.Count) processes)..."
    $procs | Stop-Process -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 4
    Get-Process Cursor -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 2
  }
}

$env:GROK_BUILD_APP = $GrokBuildApp
$env:CURSOR_USER_DATA = $UserData

$flag = if ($DryRun) { "" } else { "--apply" }

Write-Host "[grok-zh] step 1/2: merging language pack translations..."
python (Join-Path $root "scripts\apply_pack.py") $src $flag
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "[grok-zh] step 2/2: patching IDE UI strings (glass/desktop)..."
python (Join-Path $root "scripts\apply_glass.py") $src $flag
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

if (-not $DryRun -and -not $NoRestart) {
  $exe = Join-Path (Split-Path -Parent (Split-Path -Parent $GrokBuildApp)) "Cursor.exe"
  if (Test-Path $exe) {
    Write-Host "[grok-zh] restarting Cursor..."
    Start-Process -FilePath $exe -WindowStyle Hidden
  } else {
    Write-Host "[grok-zh] Cursor.exe not found at $exe; please start Grok Build manually."
  }
}
Write-Host "[grok-zh] done."

