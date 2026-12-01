param([string]$InstallDir = "C:\ITManager360", [int]$Port = 8080)
$ErrorActionPreference = "Stop"
if (-not $env:ITM360_ADMIN_TOKEN) { throw "Ustaw zmienną środowiskową ITM360_ADMIN_TOKEN przed startem." }
if (-not $env:ITM360_DATABASE_URL) {
  $env:ITM360_DATABASE_URL = "mssql+pyodbc://@localhost\ITM360/ITManager360?driver=ODBC+Driver+18+for+SQL+Server&trusted_connection=yes&TrustServerCertificate=yes"
}
Set-Location $InstallDir
& "$InstallDir\.venv\Scripts\python.exe" -m uvicorn app:app --host 0.0.0.0 --port $Port
