; ============================================================
; BowTally - NSIS Installer (NSIS 3.x, Modern UI 2)
; ============================================================
; Build the app first (build\build.bat), then:
;   makensis build\setup.nsi
;   makensis /DVERSION=2026.11.2 build\setup.nsi
;
; Silent-Deployment via Baramundi / MDM:
;   Einfach:        BowTally-2026.11.2-Setup.exe /S
;   Deinstallation: Uninstall.exe /S
;
; Optionale Parameter:
;   /S                Silent-Installation (kein UI)
;   /DATADIR=<pfad>   Datenverzeichnis (Standard: %APPDATA%\BowTally)
; ============================================================

Unicode true
SetCompressor /SOLID lzma

; ============================================================
; Includes
; ============================================================
!include "MUI2.nsh"
!include "x64.nsh"
!include "FileFunc.nsh"
!include "LogicLib.nsh"
!include "Sections.nsh"

; ============================================================
; Version und Konstanten
; ============================================================
!ifndef VERSION
    !define VERSION "0.4.0"
!endif

!define APPNAME       "BowTally"
!define PUBLISHER     "Jens Kaesler"
!define EXE           "BowTally.exe"
!define INSTALLERNAME "BowTally-${VERSION}-Setup"
!define UNINST_KEY    "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APPNAME}"
!define REG_APP       "Software\${PUBLISHER}\${APPNAME}"

!define HELPURL	   "https://github.com/jenskaesler/bowtally"
!define URL        "https://github.com/jenskaesler/bowtally"
!define UPDATEURL  "https://github.com/jenskaesler/bowtally/releases"

!define /date YEAR "%Y"
!define COPYRIGHT  "Copyright ${YEAR} ${PUBLISHER} - NC-Copyleft"

; ============================================================
; PE-Metadaten
; ============================================================
VIProductVersion "${VERSION}.0"
VIAddVersionKey "ProductName"      "${APPNAME}"
VIAddVersionKey "ProductVersion"   "${VERSION}"
VIAddVersionKey "CompanyName"      "${PUBLISHER}"
VIAddVersionKey "LegalCopyright"   "${COPYRIGHT}"
VIAddVersionKey "FileVersion"      "${VERSION}.0"
VIAddVersionKey "FileDescription"  "${APPNAME} Setup"
VIAddVersionKey "InternalName"     "${INSTALLERNAME}"
VIAddVersionKey "OriginalFilename" "${INSTALLERNAME}.exe"

; ============================================================
; MUI-Einstellungen
; ============================================================
!define MUI_ICON    "..\assets\icon.ico"
!define MUI_UNICON  "..\assets\icon.ico"
!define MUI_ABORTWARNING
!define MUI_LICENSEPAGE_CHECKBOX
!define MUI_COMPONENTSPAGE_SMALLDESC

; Sidebar-Bild (Welcome- und Finish-Seite), 164x314 px, 24-Bit BMP
!define MUI_WELCOMEFINISHPAGE_BITMAP   "..\assets\wizard.bmp"
!define MUI_UNWELCOMEFINISHPAGE_BITMAP "..\assets\wizard.bmp"

; Header-Bild (alle anderen Seiten), 150x57 px, 24-Bit BMP
!define MUI_HEADERIMAGE
!define MUI_HEADERIMAGE_BITMAP   "..\assets\header.bmp"
!define MUI_HEADERIMAGE_UNBITMAP "..\assets\header.bmp"
!define MUI_HEADERIMAGE_RIGHT

!define MUI_WELCOMEPAGE_TITLE_3LINES

!define MUI_FINISHPAGE_TEXT_LARGE
!define MUI_FINISHPAGE_LINK          "GitHub Repository"
!define MUI_FINISHPAGE_LINK_LOCATION "${URL}"

; App nach Installation als normaler Benutzer starten, nicht elevated.
; Explorer erbt das Token des eingeloggten Benutzers, nicht das des Installers.
!define MUI_FINISHPAGE_RUN
!define MUI_FINISHPAGE_RUN_TEXT     "$(MSG_LAUNCH)"
!define MUI_FINISHPAGE_RUN_FUNCTION LaunchAsUser

; ============================================================
; Seiten - Installer
; ============================================================
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "..\LICENSE"
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES

!define MUI_PAGE_HEADER_TEXT        	"$(MSG_INFO_HEADER)"
!define MUI_PAGE_HEADER_SUBTEXT     	"$(MSG_INFO_SUBHEADER)"
!define MUI_LICENSEPAGE_TEXT_TOP    	"$(MSG_INFO_INTRO)"
!define MUI_LICENSEPAGE_BUTTON      	"$(^NextBtn)"
!define MUI_FINISHPAGE_SHOWREADME 		"$INSTDIR\docs\license.txt"
!define MUI_FINISHPAGE_SHOWREADME_TEXT 	"$(MSG_License)"

!insertmacro MUI_PAGE_FINISH

; ============================================================
; Seiten - Deinstaller
; ============================================================
!insertmacro MUI_UNPAGE_WELCOME
!insertmacro MUI_UNPAGE_COMPONENTS
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_UNPAGE_FINISH

; ============================================================
; Sprachen (Deutsch zuerst = Standard)
; ============================================================
!insertmacro MUI_LANGUAGE "German"
!insertmacro MUI_LANGUAGE "English"

; ============================================================
; Sprachstrings - Deutsch
; ============================================================
LangString MSG_LAUNCH           ${LANG_GERMAN} "${APPNAME} jetzt starten"
LangString MSG_INFO_HEADER      ${LANG_GERMAN} "Hinweise"
LangString MSG_INFO_SUBHEADER   ${LANG_GERMAN} "Wo BowTally Ihre Daten speichert"
LangString MSG_INFO_INTRO       ${LANG_GERMAN} "Bitte beachten Sie:"
LangString MSG_UPGRADE          ${LANG_GERMAN} "${APPNAME} ist bereits in Version $R0 installiert.$\n$\nMöchten Sie ein Update auf Version ${VERSION} durchführen?$\n$\nIhre Turnierdaten und Einstellungen bleiben erhalten."
LangString MSG_COPYING          ${LANG_GERMAN} "Kopiere Programmdateien..."
LangString MSG_SHORTCUTS        ${LANG_GERMAN} "Erstelle Verküpfungen..."
LangString MSG_REGISTRY         ${LANG_GERMAN} "Schreibe Registry-Einträge..."
LangString MSG_DONE             ${LANG_GERMAN} "Installation abgeschlossen."
LangString MSG_KEEP_DATA        ${LANG_GERMAN} "Hinweis: Turnierdaten unter %APPDATA%\BowTally wurden nicht entfernt."
LangString MSG_DATADIR_PARAM    ${LANG_GERMAN} "Datenverzeichnis: $R1"
LangString ERR_NO_64BIT         ${LANG_GERMAN} "BowTally benötigt ein 64-Bit-Windows."
LangString MSG_REMOVE_USERDATA  ${LANG_GERMAN} "ACHTUNG: Alle Turnierdaten, Teilnehmer und Ergebnisse werden unwiderruflich gelöscht!$\n$\nFortfahren und Daten entfernen?"
LangString MSG_USERDATA_REMOVED ${LANG_GERMAN} "Turnierdaten wurden vollständig entfernt."
LangString DESC_UnMain          ${LANG_GERMAN} "Entfernt BowTally und alle Programmkomponenten."
LangString DESC_UnUserData      ${LANG_GERMAN} "Entfernt alle Turnierdaten und Einstellungen."
LangString MSG_License			${LANG_GERMAN} "Linzenztext anzeigen"

; ============================================================
; Sprachstrings - Englisch
; ============================================================
LangString MSG_LAUNCH           ${LANG_ENGLISH} "Launch ${APPNAME} now"
LangString MSG_INFO_HEADER      ${LANG_ENGLISH} "Information"
LangString MSG_INFO_SUBHEADER   ${LANG_ENGLISH} "Where BowTally stores your data"
LangString MSG_INFO_INTRO       ${LANG_ENGLISH} "Please note:"
LangString MSG_UPGRADE          ${LANG_ENGLISH} "${APPNAME} version $R0 is already installed.$\n$\nDo you want to update to version ${VERSION}?$\n$\nYour tournament data and settings will be preserved."
LangString MSG_COPYING          ${LANG_ENGLISH} "Copying program files..."
LangString MSG_SHORTCUTS        ${LANG_ENGLISH} "Creating shortcuts..."
LangString MSG_REGISTRY         ${LANG_ENGLISH} "Writing registry entries..."
LangString MSG_DONE             ${LANG_ENGLISH} "Installation complete."
LangString MSG_KEEP_DATA        ${LANG_ENGLISH} "Note: Tournament data at %APPDATA%\BowTally was not removed."
LangString MSG_DATADIR_PARAM    ${LANG_ENGLISH} "Data directory: $R1"
LangString ERR_NO_64BIT         ${LANG_ENGLISH} "BowTally requires a 64-bit version of Windows."
LangString MSG_REMOVE_USERDATA  ${LANG_ENGLISH} "WARNING: All tournament data, participants and results will be permanently deleted!$\n$\nProceed and remove data?"
LangString MSG_USERDATA_REMOVED ${LANG_ENGLISH} "Tournament data has been completely removed."
LangString DESC_UnMain          ${LANG_ENGLISH} "Removes BowTally and all program components."
LangString DESC_UnUserData      ${LANG_ENGLISH} "Removes all tournament data and settings."
LangString MSG_License			${LANG_ENGLISH} "Show license"

; ============================================================
; Allgemein
; ============================================================
Name "${APPNAME} ${VERSION}"
OutFile "dist\${INSTALLERNAME}.exe"
InstallDir "$PROGRAMFILES64\${PUBLISHER}\${APPNAME}"
InstallDirRegKey HKLM "${UNINST_KEY}" "InstallLocation"
RequestExecutionLevel admin
BrandingText "${APPNAME} ${VERSION} by ${PUBLISHER}"
ShowInstDetails   show
ShowUninstDetails show

ManifestDPIAware true
ManifestSupportedOS all

!define MUI_LANGDLL_ALLLANGUAGES
!define MUI_LANGDLL_REGISTRY_ROOT      "HKLM"
!define MUI_LANGDLL_REGISTRY_KEY       "${REG_APP}"
!define MUI_LANGDLL_REGISTRY_VALUENAME "InstallerLanguage"
!insertmacro MUI_RESERVEFILE_LANGDLL

; ============================================================
; Callbacks
; ============================================================
Function .onInit
    IfSilent +2
        !insertmacro MUI_LANGDLL_DISPLAY

    ${IfNot} ${RunningX64}
        MessageBox MB_ICONSTOP "$(ERR_NO_64BIT)"
        Abort
    ${EndIf}
    ; -------------------------------------------------------
    ; DB Migration sicherstellen (alle fehlenden Migrationen ausführen)
    ; -------------------------------------------------------
    ; Pfad zur Users-Datenbank ermitteln (Roaming-AppData)
    StrCpy $R0 "$APPDATA\BowTally\bowtally.db"

    ; Migrationsskript in eine temporäre Datei schreiben und mit dem
    ; gebündelten Python ausführen (robuster als ein -c Einzeiler mit
    ; Zeilenumbrüchen und Quotes). sqlalchemy.url wird explizit auf die
    ; echte Nutzer-Datenbank gesetzt, statt den Default aus alembic.ini
    ; (sqlite:///bowtally_dev.db) zu verwenden.
    FileOpen $R2 "$TEMP\bowtally_migrate.py" w
    FileWrite $R2 "from alembic import command$\r$\n"
    FileWrite $R2 "from alembic.config import Config$\r$\n"
    FileWrite $R2 "cfg = Config(r'$INSTDIR\_internal\bowtally\database\alembic.ini')$\r$\n"
    FileWrite $R2 "cfg.set_main_option('script_location', r'$INSTDIR\_internal\bowtally\database\migrations')$\r$\n"
    FileWrite $R2 "cfg.set_main_option('sqlalchemy.url', 'sqlite:///' + r'$R0'.replace(chr(92), '/'))$\r$\n"
    FileWrite $R2 "command.upgrade(cfg, 'head')$\r$\n"
    FileClose $R2
    ExecWait '"$INSTDIR\_internal\python.exe" "$TEMP\bowtally_migrate.py"'
    Delete "$TEMP\bowtally_migrate.py"
    SetRegView 64
FunctionEnd

Function un.onInit
    SetRegView 64
    ; Sprache aus Registry lesen — kein Dialog, Installationssprache gilt auch hier.
    ReadRegDWORD $R0 HKLM "${REG_APP}" "InstallerLanguage"
    ${If} $R0 != ""
        StrCpy $LANGUAGE $R0
    ${EndIf}
FunctionEnd

; App als normaler Benutzer starten (nicht elevated).
; Explorer erbt das Token des eingeloggten Benutzers, nicht das des Installers.
Function LaunchAsUser
    Exec '"$WINDIR\explorer.exe" "$INSTDIR\${EXE}"'
FunctionEnd

; ============================================================
; Sections - Installer
; ============================================================
Section "${APPNAME}" SecMain
    SectionIn RO
    Call CheckUpgrade

    SetShellVarContext all
    SetRegView 64
    SetOverwrite on
    SetOutPath "$INSTDIR"

    ; -------------------------------------------------------
    ; Programmdateien installieren
    ; PyInstaller-Bundle: _internal-Ordner vor dem Schreiben
    ; entfernen, damit veraltete Dateien nicht zurueckbleiben.
    ; -------------------------------------------------------
    DetailPrint "$(MSG_COPYING)"
    RMDir /r "$INSTDIR\_internal"
    File /r "dist\BowTally\*"
	
	; Lizenzdatei ins docs-Verzeichnis kopieren
	SetOutPath "$INSTDIR\docs"
	File /oname=LICENSE.txt "..\LICENSE"
	SetOutPath "$INSTDIR"
	
	; Changelog ins docs-Verzeichnis kopieren
	SetOutPath "$INSTDIR\docs"
	File /oname=CHANGELOG.md "..\CHANGELOG.md"
	SetOutPath "$INSTDIR"

    WriteUninstaller "$INSTDIR\Uninstall.exe"

    ; Silent-Install startet App automatisch (kein Finish-Dialog)
    IfSilent 0 +2
    Exec '"$WINDIR\explorer.exe" "$INSTDIR\${EXE}"'

    ; -------------------------------------------------------
    ; Start Menu
    ; -------------------------------------------------------
    DetailPrint "$(MSG_SHORTCUTS)"
    CreateDirectory "$SMPROGRAMS\${APPNAME}"
    CreateShortcut "$SMPROGRAMS\${APPNAME}\${APPNAME}.lnk" \
        "$INSTDIR\${EXE}" "" "$INSTDIR\${EXE}" 0 SW_SHOWNORMAL "" \
        "3D-Bogenturniere verwalten"
    CreateShortcut "$SMPROGRAMS\${APPNAME}\${APPNAME} deinstallieren.lnk" \
        "$INSTDIR\Uninstall.exe"

    ; -------------------------------------------------------
    ; Silent-Parameter auswerten
    ; -------------------------------------------------------
    ${GetParameters} $R0
    ${GetOptions} $R0 "/DATADIR=" $R1
    ${If} $R1 != ""
        WriteRegStr HKCU "${REG_APP}" "DataDir" "$R1"
        DetailPrint "$(MSG_DATADIR_PARAM)"
    ${EndIf}

    ; -------------------------------------------------------
    ; Registry
    ; -------------------------------------------------------
    DetailPrint "$(MSG_REGISTRY)"

    ${GetSize} "$INSTDIR" "/S=0K" $0 $1 $2
    IntFmt $0 "0x%08X" $0

    WriteRegStr   HKLM "${UNINST_KEY}" "DisplayName"          "${APPNAME}"
    WriteRegStr   HKLM "${UNINST_KEY}" "DisplayVersion"       "${VERSION}"
    WriteRegStr   HKLM "${UNINST_KEY}" "Publisher"            "${PUBLISHER}"
    WriteRegStr   HKLM "${UNINST_KEY}" "URLInfoAbout"         "${URL}"
    WriteRegStr   HKLM "${UNINST_KEY}" "HelpLink"             "${URL}"
    WriteRegStr   HKLM "${UNINST_KEY}" "URLUpdateInfo"        "${UPDATEURL}"
    WriteRegStr   HKLM "${UNINST_KEY}" "DisplayIcon"          "$INSTDIR\${EXE}"
    WriteRegStr   HKLM "${UNINST_KEY}" "InstallLocation"      "$INSTDIR"
    WriteRegStr   HKLM "${UNINST_KEY}" "UninstallString"      '"$INSTDIR\Uninstall.exe"'
    WriteRegStr   HKLM "${UNINST_KEY}" "QuietUninstallString" '"$INSTDIR\Uninstall.exe" /S'
    WriteRegDWORD HKLM "${UNINST_KEY}" "EstimatedSize"        "$0"
    WriteRegDWORD HKLM "${UNINST_KEY}" "NoModify"             1
    WriteRegDWORD HKLM "${UNINST_KEY}" "NoRepair"             1

    ; Separater App-Key fuer Upgrade-Erkennung
    WriteRegStr HKLM "${REG_APP}" "InstallDir" "$INSTDIR"
    WriteRegStr HKLM "${REG_APP}" "Version"    "${VERSION}"

    DetailPrint "$(MSG_DONE)"
SectionEnd

Section /o "Desktop-Verknüpfung" SecDesktop
    SetShellVarContext all
    CreateShortcut "$DESKTOP\${APPNAME}.lnk" "$INSTDIR\${EXE}" "" \
        "$INSTDIR\${EXE}" 0 SW_SHOWNORMAL "" "3D-Bogenturniere verwalten"
SectionEnd

; ============================================================
; Sections - Deinstaller
; ============================================================
Section "un.${APPNAME}" SecUnMain
    SectionIn RO
    SetShellVarContext all
    SetRegView 64

    Delete "$DESKTOP\${APPNAME}.lnk"
    RMDir /r "$SMPROGRAMS\${APPNAME}"
    Delete "$INSTDIR\Uninstall.exe"
    RMDir /r "$INSTDIR"

    DeleteRegKey HKLM "${UNINST_KEY}"
    DeleteRegKey HKLM "${REG_APP}"

    DetailPrint "$(MSG_KEEP_DATA)"
SectionEnd

Section /o "un.$(DESC_UnUserData)" SecUnUserData
    SetRegView 64
    ReadEnvStr $R0 APPDATA
    RMDir /r "$R0\${APPNAME}"
    DeleteRegKey HKCU "${REG_APP}"
    DetailPrint "$(MSG_USERDATA_REMOVED)"
SectionEnd

!insertmacro MUI_UNFUNCTION_DESCRIPTION_BEGIN
    !insertmacro MUI_DESCRIPTION_TEXT ${SecUnMain}     "$(DESC_UnMain)"
    !insertmacro MUI_DESCRIPTION_TEXT ${SecUnUserData} "$(DESC_UnUserData)"
!insertmacro MUI_UNFUNCTION_DESCRIPTION_END

; Warnung wenn Userdaten-Haken gesetzt wird.
Function un.onSelChange
    SectionGetFlags ${SecUnUserData} $R0
    IntOp $R1 $R0 & ${SF_SELECTED}
    ${If} $R1 = ${SF_SELECTED}
        MessageBox MB_YESNO|MB_ICONEXCLAMATION|MB_DEFBUTTON2 "$(MSG_REMOVE_USERDATA)" \
            IDYES warn_confirmed IDNO warn_abort
        warn_abort:
            IntOp $R0 $R0 & 0xFFFFFFFE   ; SF_SELECTED-Bit loeschen
            SectionSetFlags ${SecUnUserData} $R0
        warn_confirmed:
    ${EndIf}
FunctionEnd

; ============================================================
; Hilfsfunktionen
; ============================================================
Function CheckUpgrade
    ClearErrors
    ReadRegStr $R0 HKLM "${REG_APP}" "Version"
    ${If} ${Errors}
    ${OrIf} $R0 == ""
        Return  ; Erstinstall - kein Upgrade-Dialog
    ${EndIf}

    ; Im Silent-Modus: automatisch upgraden ohne Dialog
    IfSilent do_upgrade

    MessageBox MB_YESNO|MB_ICONQUESTION "$(MSG_UPGRADE)" IDYES do_upgrade IDNO do_abort
    do_upgrade:
        DetailPrint "Update von Version $R0 auf ${VERSION}..."
        ExecWait 'taskkill.exe /f /im ${EXE}' $R0
        Sleep 500
        Return
    do_abort:
        Abort
FunctionEnd
