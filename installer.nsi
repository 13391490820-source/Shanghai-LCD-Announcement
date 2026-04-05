; NSIS Installer Script - LCD Announcement System
; Usage: First build exe with PyInstaller, then compile this script

!include "MUI2.nsh"
!include "FileFunc.nsh"

; Application Info
!define APP_NAME "LCD_System"
!define APP_VERSION "2.5.0.0405"
!define APP_PUBLISHER "LCD Studio"
!define APP_WEBSITE "https://github.com/13391490820/Shanghai-LCD-Announcement"
!define APP_EXE "LCD_System.exe"

; Output filename
OutFile "LCD_System_Setup.exe"

; Default install directory
InstallDir "$PROGRAMFILES64\${APP_NAME}"
InstallDirRegKey HKCU "Software\${APP_NAME}" ""

; Request admin privileges
RequestExecutionLevel admin

; Compression
SetCompressor lzma

; MUI Settings
!define MUI_ABORTWARNING
!define MUI_ICON "${NSISDIR}\Contrib\Graphics\Icons\modern-install.ico"
!define MUI_UNICON "${NSISDIR}\Contrib\Graphics\Icons\modern-uninstall.ico"

; Welcome page
!insertmacro MUI_PAGE_WELCOME

; Directory page
!insertmacro MUI_PAGE_DIRECTORY

; Instfiles page
!insertmacro MUI_PAGE_INSTFILES

; Finish page
!define MUI_FINISHPAGE_RUN "$INSTDIR\${APP_EXE}"
!define MUI_FINISHPAGE_RUN_TEXT "Launch ${APP_NAME}"
!insertmacro MUI_PAGE_FINISH

; Uninstaller pages
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES

; Language
!insertmacro MUI_LANGUAGE "SimpChinese"

; Version info
VIProductVersion "${APP_VERSION}.0"
VIAddVersionKey /LANG=${LANG_SIMPCHINESE} "ProductName" "${APP_NAME}"
VIAddVersionKey /LANG=${LANG_SIMPCHINESE} "ProductVersion" "${APP_VERSION}"
VIAddVersionKey /LANG=${LANG_SIMPCHINESE} "CompanyName" "${APP_PUBLISHER}"
VIAddVersionKey /LANG=${LANG_SIMPCHINESE} "FileDescription" "${APP_NAME} Installer"
VIAddVersionKey /LANG=${LANG_SIMPCHINESE} "FileVersion" "${APP_VERSION}"
VIAddVersionKey /LANG=${LANG_SIMPCHINESE} "LegalCopyright" "Copyright (C) 2026 ${APP_PUBLISHER}"

; Installer Section
Section "Main Program" SecMain
    SectionIn RO
    
    ; Close running application
    ExecWait "taskkill /f /im ${APP_EXE}" $0
    Sleep 1000
    
    ; Set output path
    SetOutPath "$INSTDIR"
    
    ; Copy main executable
    File "dist\${APP_EXE}"
    
    ; Copy data folders
    SetOutPath "$INSTDIR\lcd_backgrounds"
    File /r "lcd_backgrounds\*.*"
    
    SetOutPath "$INSTDIR\line_database"
    File /r "line_database\*.*"
    
    SetOutPath "$INSTDIR\line_configs"
    File /r "line_configs\*.*"
    
    SetOutPath "$INSTDIR\audio"
    File /r "audio\*.*"
    
    SetOutPath "$INSTDIR\templates"
    File /r "templates\*.*"
    
    ; Copy update files
    SetOutPath "$INSTDIR"
    File "updater.py"
    File "version.json"
    
    ; Create config if not exists
    ${IfNot} ${FileExists} "$INSTDIR\update_config.json"
        File "update_config.json"
    ${EndIf}
    
    ; Create uninstaller
    WriteUninstaller "$INSTDIR\Uninstall.exe"
    
    ; Create start menu shortcuts
    CreateDirectory "$SMPROGRAMS\${APP_NAME}"
    CreateShortcut "$SMPROGRAMS\${APP_NAME}\${APP_NAME}.lnk" "$INSTDIR\${APP_EXE}"
    CreateShortcut "$SMPROGRAMS\${APP_NAME}\Uninstall ${APP_NAME}.lnk" "$INSTDIR\Uninstall.exe"
    
    ; Create desktop shortcut
    CreateShortcut "$DESKTOP\${APP_NAME}.lnk" "$INSTDIR\${APP_EXE}"
    
    ; Registry info for uninstaller
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "DisplayName" "${APP_NAME}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "UninstallString" "$INSTDIR\Uninstall.exe"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "DisplayIcon" "$INSTDIR\${APP_EXE}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "DisplayVersion" "${APP_VERSION}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "Publisher" "${APP_PUBLISHER}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "URLInfoAbout" "${APP_WEBSITE}"
    
    ; Calculate install size
    ${GetSize} "$INSTDIR" "/S=0K" $0 $1 $2
    IntFmt $0 "0x%08X" $0
    WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" "EstimatedSize" "$0"
    
SectionEnd

; Uninstaller Section
Section "Uninstall"
    
    ; Delete files
    Delete "$INSTDIR\${APP_EXE}"
    Delete "$INSTDIR\Uninstall.exe"
    Delete "$INSTDIR\updater.py"
    Delete "$INSTDIR\version.json"
    Delete "$INSTDIR\update_config.json"
    Delete "$INSTDIR\lcd_config.json"
    
    ; Delete folders
    RMDir /r "$INSTDIR\lcd_backgrounds"
    RMDir /r "$INSTDIR\line_database"
    RMDir /r "$INSTDIR\line_configs"
    RMDir /r "$INSTDIR\audio"
    RMDir /r "$INSTDIR\templates"
    RMDir /r "$INSTDIR\backup"
    RMDir /r "$INSTDIR\__pycache__"
    
    ; Delete shortcuts
    Delete "$SMPROGRAMS\${APP_NAME}\${APP_NAME}.lnk"
    Delete "$SMPROGRAMS\${APP_NAME}\Uninstall ${APP_NAME}.lnk"
    RMDir "$SMPROGRAMS\${APP_NAME}"
    Delete "$DESKTOP\${APP_NAME}.lnk"
    
    ; Remove install directory
    RMDir "$INSTDIR"
    
    ; Remove registry keys
    DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}"
    DeleteRegKey HKCU "Software\${APP_NAME}"
    
SectionEnd

; Success message
Function .onInstSuccess
    MessageBox MB_OK "${APP_NAME} v${APP_VERSION} installed successfully!"
FunctionEnd
