$ErrorActionPreference = "Stop"
$ISCCCandidates = @(
  "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
  "$env:ProgramFiles\Inno Setup 6\ISCC.exe"
)
$ISCC = $ISCCCandidates | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $ISCC) {
  throw "Nie znaleziono ISCC.exe. Zainstaluj Inno Setup 6 z https://jrsoftware.org/isinfo.php i uruchom skrypt ponownie."
}
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$Iss = Join-Path $ProjectRoot "installer\ITManager360Client.iss"
& $ISCC $Iss
if ($LASTEXITCODE -ne 0) { throw "Kompilacja instalatora nie powiodła się (kod $LASTEXITCODE)." }
$Exe = Join-Path $ProjectRoot "installer\Output\ITManager360ClientSetup.exe"
if (-not (Test-Path $Exe)) { throw "Kompilator zakończył pracę, ale plik EXE nie został znaleziony." }
Write-Host "Gotowe: $Exe" -ForegroundColor Green
