param([string]$InstallDir = "C:\ITManager360")
$ErrorActionPreference = "Stop"
$Source = Join-Path $PSScriptRoot "..\server"
New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null
Copy-Item -Path (Join-Path $Source "*") -Destination $InstallDir -Recurse -Force
$Python = Get-Command python -ErrorAction SilentlyContinue
if (-not $Python) { throw "Nie znaleziono Python 3.11+. Zainstaluj Python i ponów instalację." }
Push-Location $InstallDir
python -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install --upgrade pip
& ".\.venv\Scripts\pip.exe" install -r requirements.txt
Pop-Location
Write-Host "Serwer zainstalowany w $InstallDir"
Write-Host "Ustaw ITM360_ADMIN_TOKEN jako zmienną środowiskową przed uruchomieniem."
Write-Host "Uruchom scripts\start_server.ps1"
