[Setup]
AppId={{7C1E5B8A-3F42-4D9B-9A61-2D7E8C41B5F0}
AppName=MST Clicker
AppVersion=1.2.0
AppPublisher=MST Team
DefaultDirName={autopf}\MST Clicker
DefaultGroupName=MST Clicker
PrivilegesRequired=lowest
ShowLanguageDialog=yes
UsePreviousLanguage=no
SetupIconFile=assets\logo.ico
UninstallDisplayIcon={app}\MST Clicker.exe
OutputDir=release
OutputBaseFilename=MSTClicker-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "tr"; MessagesFile: "compiler:Languages\Turkish.isl"
Name: "ru"; MessagesFile: "compiler:Languages\Russian.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "dist\MST Clicker\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\MST Clicker"; Filename: "{app}\MST Clicker.exe"
Name: "{autodesktop}\MST Clicker"; Filename: "{app}\MST Clicker.exe"; Tasks: desktopicon

[Registry]
; the app reads the language chosen in Setup
Root: HKCU; Subkey: "Software\MST Team\MST Clicker"; ValueType: string; ValueName: "language"; ValueData: "{language}"

[Run]
Filename: "{app}\MST Clicker.exe"; Description: "{cm:LaunchProgram,MST Clicker}"; Flags: nowait postinstall skipifsilent
