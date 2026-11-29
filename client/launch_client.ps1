param([string]$ServerUrl = "")
$ErrorActionPreference = "Stop"
$ConfigDir = Join-Path $env:ProgramData "ITManager360"
$ConfigFile = Join-Path $ConfigDir "client.ini"
if (-not $ServerUrl -and (Test-Path $ConfigFile)) {
  $line = Get-Content $ConfigFile | Where-Object { $_ -match "^ServerUrl=" } | Select-Object -First 1
  if ($line) { $ServerUrl = $line.Substring("ServerUrl=".Length) }
}
if (-not $ServerUrl) { $ServerUrl = Read-Host "Podaj adres serwera, np. https://itmanager.firma.local" }
if ($ServerUrl -notmatch "^https?://") { throw "Adres musi zaczynać się od http:// lub https://" }
$ServerUrl = $ServerUrl.TrimEnd("/")
New-Item -ItemType Directory -Force -Path $ConfigDir | Out-Null
"ServerUrl=$ServerUrl" | Set-Content -Path $ConfigFile -Encoding UTF8
$Edge = "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"
if (-not (Test-Path $Edge)) { $Edge = "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe" }
if (-not (Test-Path $Edge)) { throw "Nie znaleziono Microsoft Edge." }
Start-Process $Edge -ArgumentList @("--app=$ServerUrl","--no-first-run")
