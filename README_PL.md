# IT Manager 360 – pakiet startowy (MVP)

## Co zawiera
- `server/` – serwer aplikacji FastAPI + SQLite, interfejs WWW i API.
- `client/` – cienki klient Windows uruchamiający interfejs serwera w Microsoft Edge w trybie aplikacji.
- `installer/` – skrypt Inno Setup do zbudowania instalatora klienta `.exe`.
- `scripts/` – skrypty uruchomienia i konfiguracji serwera Windows.

## Ważne ograniczenie
To jest **pakiet prototypowy/MVP**, a nie gotowy do produkcji system kadrowy ani system do monitorowania aktywności pracowników. Nie zawiera jeszcze pełnego SSO Entra ID, MFA, kompletnego RBAC, TLS, kopii zapasowych ani twardnienia serwera. Nie należy wystawiać go do Internetu ani używać z danymi osobowymi/produkcyjnymi przed wdrożeniem tych zabezpieczeń i audytem.

## Wymagania
- Windows 10/11 64-bit na komputerach użytkowników.
- Windows Server 2019/2022/2025 lub Windows 10/11 64-bit dla serwera.
- Python 3.11+ na serwerze.
- Microsoft Edge na komputerze klienta.
- Inno Setup 6 (tylko do zbudowania instalatora EXE).

## Uruchomienie serwera – Windows
1. Rozpakuj katalog `server` na serwerze, np. `C:\ITManager360\server`.
2. Uruchom PowerShell jako administrator.
3. Wykonaj `scripts\install_server.ps1` (ustaw ścieżkę `$InstallDir`, jeśli inna).
4. Skonfiguruj zmienne środowiskowe:
   - `ITM360_ADMIN_TOKEN` – długi, losowy sekret administracyjny.
   - `ITM360_HOST` – domyślnie `0.0.0.0`.
   - `ITM360_PORT` – domyślnie `8080`.
5. Uruchom `scripts\start_server.ps1`.
6. Otwórz `http://ADRES_SERWERA:8080`.

Dla testów w sieci lokalnej można użyć HTTP, ale przed wdrożeniem produkcyjnym skonfiguruj HTTPS (np. reverse proxy IIS) i ogranicz dostęp regułami zapory.

## Instalator klienta
1. Zainstaluj Inno Setup 6 na komputerze Windows.
2. Otwórz `installer\ITManager360Client.iss`.
3. Zbuduj instalator. Wynik: `Output\ITManager360ClientSetup.exe`.
4. Instalator poprosi o adres serwera i zapisze go w `C:\ProgramData\ITManager360\client.ini`.
5. Skrót „IT Manager 360” uruchamia Edge w trybie aplikacji.

Można też uruchomić klienta bez instalatora: `client\launch_client.ps1 -ServerUrl http://ADRES_SERWERA:8080`.

## Dane i kopie
Baza SQLite tworzy się automatycznie jako `server\data\itmanager360.db`. Przed aktualizacją wykonaj kopię katalogu `data`. W MVP nie ma automatycznego harmonogramu backupu.

## Konta i bezpieczeństwo
Interfejs MVP jest przeznaczony do kontrolowanego testu w zaufanej sieci. Token administratora chroni endpointy administracyjne API, ale nie zastępuje uwierzytelniania użytkowników ani autoryzacji per-pracownik. Przed wdrożeniem należy dodać Entra ID/OIDC, role i zakresy dostępu po stronie serwera, HTTPS, audyt odporny na manipulację, politykę retencji oraz testy bezpieczeństwa.


## Automatyczne zbudowanie instalatora EXE (bez kompilowania lokalnie)

W pakiecie znajduje się workflow GitHub Actions: `.github/workflows/build-installer.yml`.
Pozwala zbudować instalator na maszynie Windows w chmurze GitHub:

1. Utwórz prywatne repozytorium na GitHubie.
2. Wgraj do repozytorium całą zawartość rozpakowanego pakietu (łącznie z ukrytym katalogiem `.github`).
3. Otwórz zakładkę **Actions** i wybierz **Build IT Manager 360 Windows installer**.
4. Kliknij **Run workflow**. Alternatywnie workflow uruchomi się po zmianie plików w odpowiednich katalogach.
5. Po zakończeniu zadania otwórz jego wynik i pobierz artefakt **ITManager360ClientSetup-Windows-x64**.
6. W pobranym ZIP znajduje się `ITManager360ClientSetup.exe`.

Wymagane jest konto GitHub i włączona funkcja Actions dla repozytorium. Ten sposób nie wymaga instalowania Inno Setup ani kompilatora na Twoim komputerze.

Uwaga: workflow buduje instalator klienta Thin Client. Serwer aplikacji nadal należy zainstalować i uruchomić zgodnie z `README_PL.md`. Pakiet pozostaje prototypem MVP; przed użyciem produkcyjnym wymagane jest wdrożenie zabezpieczeń opisanych w instrukcji.
