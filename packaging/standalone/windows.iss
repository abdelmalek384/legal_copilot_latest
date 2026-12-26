; Acceptance installer only. No elevated privileges, service registration or server credentials.
[Setup]
SetupIconFile=LegalForToday.ico
UninstallDisplayIcon={app}\LegalCopilot.exe
AppId=LegalCopilotStandaloneTest
AppName=Legal Copilot Standalone Test
AppVersion={#Version}
DefaultDirName={localappdata}\Programs\LegalCopilotStandaloneTest
PrivilegesRequired=lowest
OutputBaseFilename=LegalCopilot-Standalone-Test
Compression=lzma2
SolidCompression=yes
CloseApplications=yes
RestartApplications=no
[Files]
Source: "{#Payload}\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion
[Tasks]
Name: "login"; Description: "Open Legal for Today and the browser at sign-in"; Flags: unchecked
[Icons]
Name: "{userprograms}\Legal for Today Recovery"; Filename: "{app}\LegalCopilot.exe"; Parameters: "--recover"
Name: "{userprograms}\Legal Copilot Standalone Test"; Filename: "{app}\LegalCopilot.exe"; IconFilename: "{app}\LegalCopilot.exe"; IconIndex: 0
Name: "{userstartup}\Legal Copilot Standalone Test"; Filename: "{app}\LegalCopilot.exe"; IconFilename: "{app}\LegalCopilot.exe"; IconIndex: 0; Tasks: login
[Run]
Filename: "{app}\LegalCopilot.exe"; Description: "Open local office"; Flags: postinstall nowait skipifsilent
[Code]
function InitializeSetup(): Boolean;
var
  Current, Candidate: Int64;
  Installed: String;
begin
  Result := True;
  if RegQueryStringValue(HKCU, 'Software\Microsoft\Windows\CurrentVersion\Uninstall\LegalCopilotStandaloneTest_is1', 'DisplayVersion', Installed) then begin
    Result := StrToVersion(Installed, Current) and StrToVersion('{#Version}', Candidate);
    if Result then Result := ComparePackedVersion(Candidate, Current) > 0;
    if not Result then MsgBox('Use a newer installer. Existing office data has not been changed.', mbError, MB_OK);
  end;
end;
