param([string]$InstallDir = "C:\ITManager360")
$ErrorActionPreference = "Stop"
if (-not $env:ITM360_ADMIN_TOKEN) {
  $env:ITM360_ADMIN_TOKEN = Read-Host "Wprowadź długi token administratora"
}
$env:ITM360_HOST = "0.0.0.0"
$env:ITM360_PORT = "8080"
Set-Location $InstallDir
& "$InstallDir\.venv\Scripts\python.exe" -m uvicorn app:app --host $env:ITM360_HOST --port $env:ITM360_PORT
