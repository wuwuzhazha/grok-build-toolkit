param(
  [string]$GrokBuildApp = "D:\Grok Build\resources\app",
  [string]$UserData = "$env:APPDATA\Cursor",
  [switch]$NoRestart
)
$ErrorActionPreference = "Stop"
function Restore-Backup($target) {
  foreach ($suffix in @(".bak-grokzh",".orig-grokzh")) {
    $bak = "$target$suffix"
    if (Test-Path $bak) {
      Copy-Item $bak $target -Force
      Write-Host "[grok-zh] restored $target"
      return $true
    }
  }
  return $false
}
$procs = Get-Process Cursor -ErrorAction SilentlyContinue
if ($procs -and -not $NoRestart) {
  $procs | Stop-Process -ErrorAction SilentlyContinue
  Start-Sleep -Seconds 4
  Get-Process Cursor -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
  Start-Sleep -Seconds 2
}
$wb = Join-Path $GrokBuildApp "out\vs\workbench"
Restore-Backup (Join-Path $wb "workbench.desktop.main.js") | Out-Null
Restore-Backup (Join-Path $wb "workbench.glass.main.js") | Out-Null
Restore-Backup (Join-Path $GrokBuildApp "product.json") | Out-Null
# language pack restore
$extRoot = Join-Path $env:USERPROFILE ".cursor\extensions"
$packs = Get-ChildItem $extRoot -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -like "*language-pack-zh-hans*" }
foreach ($pk in $packs) {
  Restore-Backup (Join-Path $pk.FullName "translations\main.i18n.json") | Out-Null
}
Restore-Backup (Join-Path $UserData "languagepacks.json") | Out-Null
# clear nls caches
$clp = Join-Path $UserData "clp"
if (Test-Path $clp) {
  Get-ChildItem $clp -Directory | Where-Object { $_.Name -like "*.zh-cn" } | ForEach-Object {
    cmd /c rmdir /s /q $_.FullName 2>$null
    Write-Host "[grok-zh] cleared cache $($_.Name)"
  }
}
if (-not $NoRestart) {
  $exe = Join-Path (Split-Path -Parent (Split-Path -Parent $GrokBuildApp)) "Cursor.exe"
  if (Test-Path $exe) { Start-Process -FilePath $exe -WindowStyle Hidden }
}
Write-Host "[grok-zh] uninstall done."
