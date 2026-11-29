#define MyAppName "IT Manager 360 Client"
#define MyAppVersion "0.1.0"
[Setup]
AppId={{8E21B610-9B72-4A60-93C2-1A3600000001}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
DefaultDirName={autopf}\IT Manager 360
DefaultGroupName=IT Manager 360
OutputDir=Output
OutputBaseFilename=ITManager360ClientSetup
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=admin
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
[Files]
Source: "..\client\launch_client.ps1"; DestDir: "{app}"; Flags: ignoreversion
[Dirs]
Name: "{commonappdata}\ITManager360"
[Icons]
Name: "{autoprograms}\IT Manager 360"; Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\launch_client.ps1"""; WorkingDir: "{app}"
Name: "{autodesktop}\IT Manager 360"; Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\launch_client.ps1"""; WorkingDir: "{app}"
[Code]
var ServerPage: TInputQueryWizardPage;
procedure InitializeWizard;
begin
  ServerPage := CreateInputQueryPage(wpSelectDir, 'Połączenie z serwerem', 'Adres centralnego serwera IT Manager 360', 'Wpisz adres serwera, np. https://itmanager.firma.local');
  ServerPage.Add('Adres serwera:', False);
  ServerPage.Values[0] := 'http://localhost:8080';
end;
procedure CurStepChanged(CurStep: TSetupStep);
var ConfigPath, ConfigText: String;
begin
  if CurStep = ssPostInstall then
  begin
    ConfigPath := ExpandConstant('{commonappdata}\ITManager360\client.ini');
    ConfigText := 'ServerUrl=' + Trim(ServerPage.Values[0]);
    SaveStringToFile(ConfigPath, ConfigText, False);
  end;
end;
