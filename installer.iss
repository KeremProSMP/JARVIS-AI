[Setup]
AppId={{A3F8E5D4-2C1B-4E6A-9F70-1D4A6C8B2E11}
AppName=JARVIS
AppVersion=1.0.0
AppPublisher=Rex Studios
DefaultDirName={autopf}\Rex Studios\JARVIS
DefaultGroupName=JARVIS
OutputDir=installer-output
OutputBaseFilename=JARVIS-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=lowest
[Files]
Source: "dist\JARVIS.exe"; DestDir: "{app}"; Flags: ignoreversion
[Icons]
Name: "{group}\JARVIS"; Filename: "{app}\JARVIS.exe"
Name: "{autodesktop}\JARVIS"; Filename: "{app}\JARVIS.exe"; Tasks: desktopicon
[Tasks]
Name: "desktopicon"; Description: "Masaüstü kısayolu oluştur"; GroupDescription: "Ek seçenekler:"
[Run]
Filename: "{app}\JARVIS.exe"; Description: "JARVIS'i başlat"; Flags: postinstall nowait skipifsilent
