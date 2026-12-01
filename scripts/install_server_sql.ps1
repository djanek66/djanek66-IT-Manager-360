param(
  [string]$InstallDir = "C:\ITManager360",
  [string]$SqlInstance = ".\ITM360"
)
$ErrorActionPreference = "Stop"
$Source = Join-Path $PSScriptRoot "..\server"
New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null
Copy-Item -Path (Join-Path $Source "*") -Destination $InstallDir -Recurse -Force
$Python = Get-Command python -ErrorAction SilentlyContinue
if (-not $Python) { throw "Zainstaluj Python 3.11+ x64." }
$sqlcmd = Get-Command sqlcmd -ErrorAction SilentlyContinue
if (-not $sqlcmd) { throw "Nie znaleziono sqlcmd. Zainstaluj SQL Server Express oraz narzędzia SQL command-line (sqlcmd)." }
$sqlFile = Join-Path $PSScriptRoot "..\database\01_create_database.sql"
& $sqlcmd.Source -S $SqlInstance -E -b -i $sqlFile
if ($LASTEXITCODE -ne 0) { throw "Nie udało się utworzyć bazy ITManager360 na instancji $SqlInstance." }
# ODBC Driver 18 for SQL Server must be installed on the server.
$env:ITM360_DATABASE_URL = "mssql+pyodbc://@localhost\ITM360/ITManager360?driver=ODBC+Driver+18+for+SQL+Server&trusted_connection=yes&TrustServerCertificate=yes"
Push-Location $InstallDir
python -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install --upgrade pip
& ".\.venv\Scripts\pip.exe" install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw "Instalacja zależności Python nie powiodła się." }
# create_all creates application tables in the already-created SQL database
& ".\.venv\Scripts\python.exe" -c "import app; app.Base.metadata.create_all(app.engine)"
if ($LASTEXITCODE -ne 0) { throw "Nie udało się utworzyć tabel aplikacji w SQL Server." }
Pop-Location
Write-Host "Instalacja serwera i schematu SQL zakończona. Ustaw ITM360_ADMIN_TOKEN i ITM360_DATABASE_URL."
