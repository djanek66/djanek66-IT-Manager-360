# IT Manager 360 – pakiet serwerowy SQL (wersja rozwojowa)

## Co zawiera
- `server/` – FastAPI z warstwą SQLAlchemy; obsługuje SQLite (domyślnie) i Microsoft SQL Server.
- `database/01_create_database.sql` – tworzy bazę `ITManager360`.
- `scripts/install_server_sql.ps1` – instaluje aplikację i tabele w SQL Server.
- `scripts/start_server_sql.ps1` – uruchamia API.
- `scripts/backup_sql.ps1` – wykonuje kopię `.bak`.
- `client/` i `installer/` – dotychczasowy cienki klient Windows.

## Wymagania serwera
- Windows Server 2019/2022/2025 lub Windows 10/11 x64 (do testów).
- Python 3.11+ x64.
- Microsoft SQL Server Express 2022 (instancja o nazwie `ITM360`), uruchomiona i dostępna.
- Microsoft ODBC Driver 18 for SQL Server.
- Narzędzie `sqlcmd`.
- PowerShell uruchomiony jako administrator.

## Instalacja SQL
1. Zainstaluj SQL Server Express 2022 jako instancję nazwaną `ITM360`.
2. Włącz uwierzytelnianie Windows i zapewnij kontu uruchamiającemu aplikację dostęp do bazy.
3. Zainstaluj Microsoft ODBC Driver 18 oraz narzędzia `sqlcmd`.
4. Uruchom PowerShell jako administrator w rozpakowanym katalogu pakietu.
5. Wykonaj: `.\scripts\install_server_sql.ps1`.
6. Ustaw trwałą zmienną środowiskową `ITM360_ADMIN_TOKEN` na długi losowy sekret.
7. Uruchom: `.\scripts\start_server_sql.ps1`.
8. Test: `http://ADRES_SERWERA:8080/api/health`.

Skrypt tworzy bazę `ITManager360`, a SQLAlchemy automatycznie tworzy tabele `tasks` i `audit`. Połączenie domyślne używa zintegrowanego uwierzytelniania Windows do instancji `localhost\ITM360`. Jeśli używasz innej instancji lub konta SQL, ustaw `ITM360_DATABASE_URL` zgodnie z dokumentacją SQLAlchemy/pyodbc.

## Backup
Uruchom `.\scriptsackup_sql.ps1`. Dla regularnych kopii skonfiguruj Harmonogram zadań Windows. Testuj również odtwarzanie kopii.

## Ważne ograniczenia – stan funkcjonalny
To nadal wersja MVP/rozwojowa. Migracja backendu umożliwia użycie SQL Server, ale nie jest to pełny system produkcyjny. Brakuje m.in. pełnego SSO Entra ID, MFA, kompletnego RBAC, uprawnień per-pracownik, TLS/reverse proxy, instalacji serwera jako usługi Windows, testów obciążeniowych i audytu bezpieczeństwa. Panel przeglądarkowy wciąż używa wspólnego tokenu administratora do operacji zapisu. Nie używaj z danymi osobowymi/produkcyjnymi przed uzupełnieniem zabezpieczeń i testami.

## Instalator klienta
Dotychczasowy workflow buduje klienta Thin Client. Ten pakiet zawiera również źródła serwera SQL; instalator klienta nie instaluje SQL Server ani serwera aplikacji.
