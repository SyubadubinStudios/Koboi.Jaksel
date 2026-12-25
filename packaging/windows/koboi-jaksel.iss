; Windows installer. Build with packaging/windows/build.ps1, which publishes the game first.
#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif
#ifndef Source
  #define Source "..\..\artifacts\win-x64"
#endif

[Setup]
AppId={{6B0E3B0B-6C1B-4D0B-9D3C-2F1C5A7E4B11}
AppName=Koboi Jaksel
AppVersion={#AppVersion}
AppPublisher=Syubadubin Studios
AppPublisherURL=https://github.com/SyubadubinStudios/Koboi.Jaksel
AppSupportURL=https://github.com/SyubadubinStudios/Koboi.Jaksel/issues
AppCopyright=Ariana Mischa Fadhila and Raihanna Feyza Jasmine, Syubadubin Studios
VersionInfoVersion={#AppVersion}
DefaultDirName={autopf}\Koboi Jaksel
DefaultGroupName=Koboi Jaksel
DisableProgramGroupPage=yes
; No administrator rights needed: installs for the current user unless they choose otherwise.
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.17763
LicenseFile=..\..\LICENSE
SetupIconFile=..\..\src\KoboiJaksel.Blazor\wwwroot\favicon.ico
UninstallDisplayIcon={app}\KoboiJaksel.exe
UninstallDisplayName=Koboi Jaksel
WizardStyle=modern
Compression=lzma2/max
SolidCompression=yes
OutputDir=..\..\artifacts\installers
OutputBaseFilename=KoboiJaksel-{#AppVersion}-windows-x64-setup

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
en.WebView=Koboi Jaksel needs the Microsoft Edge WebView2 runtime. Setup will download it now.

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "{#Source}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Koboi Jaksel"; Filename: "{app}\KoboiJaksel.exe"
Name: "{autodesktop}\Koboi Jaksel"; Filename: "{app}\KoboiJaksel.exe"; Tasks: desktopicon

[Run]
Filename: "{tmp}\MicrosoftEdgeWebview2Setup.exe"; Parameters: "/silent /install"; StatusMsg: "{cm:WebView}"; Flags: skipifdoesntexist
Filename: "{app}\KoboiJaksel.exe"; Description: "{cm:LaunchProgram,Koboi Jaksel}"; Flags: nowait postinstall skipifsilent

[Code]
const
  Client = 'Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}';

function HasWebView2: Boolean;
var
  V: String;
begin
  Result := (RegQueryStringValue(HKLM, 'SOFTWARE\WOW6432Node\' + Client, 'pv', V) and (V <> '') and (V <> '0.0.0.0'))
    or (RegQueryStringValue(HKCU, 'Software\' + Client, 'pv', V) and (V <> '') and (V <> '0.0.0.0'));
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := '';
  if HasWebView2 then
    Exit;
  try
    DownloadTemporaryFile('https://go.microsoft.com/fwlink/p/?LinkId=2124703', 'MicrosoftEdgeWebview2Setup.exe', '', nil);
  except
    Result := 'The WebView2 runtime could not be downloaded. Connect to the internet and try again, or install it from https://developer.microsoft.com/microsoft-edge/webview2';
  end;
end;
