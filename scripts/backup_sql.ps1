param([string]$SqlInstance=".\ITM360",[string]$BackupDir="C:\ITManager360\Backups")
$ErrorActionPreference="Stop"
New-Item -ItemType Directory -Force -Path $BackupDir | Out-Null
$stamp=Get-Date -Format "yyyyMMdd-HHmmss"
$file=Join-Path $BackupDir "ITManager360-$stamp.bak"
$sql="BACKUP DATABASE [ITManager360] TO DISK=N'$($file.Replace("'","''"))' WITH INIT, COMPRESSION;"
$sqlcmd=Get-Command sqlcmd -ErrorAction Stop
& $sqlcmd.Source -S $SqlInstance -E -b -Q $sql
if ($LASTEXITCODE -ne 0) { throw "Backup SQL nie powiódł się." }
Write-Host "Utworzono kopię: $file"
