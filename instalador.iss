[Setup]
AppName=Verto
AppVersion=1.0
DefaultDirName={localappdata}\Programs\Verto
PrivilegesRequired=lowest
DisableProgramGroupPage=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=instalador
OutputBaseFilename=VertoSetup
SetupIconFile=assets\icone.ico
UninstallDisplayIcon={app}\Verto.exe
CloseApplications=yes

[Files]
Source: "dist\Verto\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{userprograms}\Verto"; Filename: "{app}\Verto.exe"; AppUserModelID: "Lucas.Verto"

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: none; ValueName: "Verto"; Flags: dontcreatekey uninsdeletevalue

[Run]
Filename: "{app}\Verto.exe"; Description: "Abrir o Verto"; Flags: nowait postinstall skipifsilent
