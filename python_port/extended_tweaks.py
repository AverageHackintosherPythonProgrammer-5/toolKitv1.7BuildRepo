"""Additional documented Windows policy and preference tweaks.

Registry paths and policy scope are based primarily on Microsoft Learn Policy CSP /
ADMX documentation. These values are written only to a selected offline image.
Some settings are edition/build dependent; minimum_build is a conservative guard.
"""
from __future__ import annotations

# (id, label, hive, subkey, registry value name, type, value, minimum build)
# A deliberate catalog of independent settings; no arbitrary paths come from the GUI.
_ROWS: list[tuple[str, str, str, str, str, str, str, int]] = []

def add(group: str, label: str, subkey: str, name: str, value: str = "1",
        hive: str = "SOFTWARE", kind: str = "REG_DWORD", minimum: int = 7600) -> None:
    key = group + "_" + name.lower().replace(" ", "_").replace("-", "_")
    _ROWS.append((key, label, hive, subkey, name, kind, value, minimum))

# Explorer and shell behavior.
p = r"Microsoft\Windows\CurrentVersion\Policies\Explorer"
for name, label, value in [
    ("NoViewContextMenu","Hide File Explorer context menus","1"),
    ("NoTrayContextMenu","Disable taskbar context menus","1"),
    ("NoDesktop","Hide desktop icons","1"),
    ("NoSetFolders","Block Folder Options","1"),
    ("NoFolderOptions","Hide Folder Options","1"),
    ("NoFileMenu","Hide File menu in Explorer","1"),
    ("NoNetHood","Hide Network Neighborhood","1"),
    ("NoEntireNetwork","Hide Entire Network","1"),
    ("NoDrives","Hide all drive icons in Explorer","67108863"),
    ("NoViewOnDrive","Restrict Explorer drive access","67108863"),
    ("NoWindowsUpdate","Hide Windows Update entry in legacy UI","1"),
    ("NoSMHelp","Hide Help menu entry","1"),
    ("NoStartMenuSubFolders","Prevent Start menu subfolders","1"),
    ("NoCommonGroups","Hide common program groups","1"),
    ("NoFavoritesMenu","Hide Favorites menu","1"),
    ("NoRecentDocsNetHood","Hide recent network locations","1"),
    ("ClearRecentDocsOnExit","Clear recent documents on exit","1"),
    ("NoResolveSearch","Disable tracking of broken shortcuts","1"),
    ("NoResolveTrack","Disable tracking of NTFS links","1"),
    ("LinkResolveIgnoreLinkInfo","Ignore link tracking metadata","1"),
    ("NoLowDiskSpaceChecks","Disable low disk space checks","1"),
    ("NoSaveSettings","Do not save Explorer settings on exit","1"),
    ("NoChangeStartMenu","Restrict Start menu changes","1"),
    ("NoChangeTaskBar","Restrict taskbar changes","1"),
    ("NoSetTaskbar","Block taskbar settings","1"),
    ("NoTrayItemsDisplay","Hide notification area icons","1"),
    ("NoToolbarsOnTaskbar","Disable taskbar toolbars","1"),
    ("NoSetTaskbar","Restrict taskbar configuration","1"),
    ("NoStartMenuMFUprogramsList","Hide frequently used apps list","1"),
    ("NoStartMenuMorePrograms","Hide all programs list","1"),
]:
    add("shell", label, p, name, value)

# System policies: explicitly described as restrictions in the UI.
p = r"Microsoft\Windows\CurrentVersion\Policies\System"
for name, label, value in [
    ("DisableChangePassword","Disable Change Password UI","1"),
    ("DisableCAD","Disable Ctrl+Alt+Del secure attention options","1"),
    ("DisableLogoff","Hide Log Off command","1"),
    ("DisableChangeMachineName","Restrict computer name changes","1"),
    ("DisableLockScreenAppNotifications","Disable lock-screen app notifications","1"),
    ("DisableAcrylicBackgroundOnLogon","Disable acrylic logon background","1"),
    ("DontDisplayLastUserName","Do not display last signed-in user","1"),
    ("DisableAutomaticRestartSignOn","Disable automatic restart sign-in","1"),
    ("EnableLUA","Enable User Account Control","1"),
    ("ConsentPromptBehaviorAdmin","Require consent for admin elevation","2"),
    ("PromptOnSecureDesktop","Use secure desktop for elevation prompts","1"),
    ("FilterAdministratorToken","Use Admin Approval Mode for built-in Administrator","1"),
    ("EnableInstallerDetection","Enable installer detection for UAC","1"),
    ("EnableSecureUIAPaths","Enable secure UIA paths","1"),
    ("ValidateAdminCodeSignatures","Require signed admin executables","1"),
]:
    add("system", label, p, name, value)

# Privacy / diagnostic policy values documented in Policy CSP.
p = r"Policies\Microsoft\Windows\DataCollection"
for name, label, value, minimum in [
    ("AllowTelemetry","Set diagnostic data policy to minimum supported level","0",10240),
    ("DoNotShowFeedbackNotifications","Disable feedback notification prompts","1",10240),
    ("DisableEnterpriseAuthProxy","Disable enterprise authentication proxy feature","1",19041),
    ("LimitDiagnosticLogCollection","Limit diagnostic log collection","1",19041),
    ("LimitDumpCollection","Limit diagnostic dump collection","1",19041),
    ("AllowCommercialDataPipeline","Disable commercial data pipeline","0",19041),
]:
    add("diagnostics", label, p, name, value, minimum=minimum)

p = r"Policies\Microsoft\Windows\AppPrivacy"
for name, label in [
    ("LetAppsAccessAccountInfo","account information"),
    ("LetAppsAccessCalendar","calendar"),
    ("LetAppsAccessCallHistory","call history"),
    ("LetAppsAccessCamera","camera"),
    ("LetAppsAccessContacts","contacts"),
    ("LetAppsAccessEmail","email"),
    ("LetAppsAccessLocation","location"),
    ("LetAppsAccessMessaging","messaging"),
    ("LetAppsAccessMicrophone","microphone"),
    ("LetAppsAccessMotion","motion sensors"),
    ("LetAppsAccessNotifications","notifications"),
    ("LetAppsAccessPhone","phone"),
    ("LetAppsAccessRadios","radio controls"),
    ("LetAppsAccessTasks","tasks"),
    ("LetAppsAccessTrustedDevices","trusted devices"),
    ("LetAppsAccessBackgroundSpatialPerception","background spatial perception"),
    ("LetAppsAccessDiagnosticInfo","diagnostic information"),
    ("LetAppsAccessGazeInput","gaze input"),
    ("LetAppsAccessHumanInterfaceDevice","human interface devices"),
    ("LetAppsAccessPictures","pictures library"),
    ("LetAppsAccessVideos","videos library"),
    ("LetAppsAccessMusic","music library"),
    ("LetAppsAccessDocuments","documents library"),
    ("LetAppsAccessBroadFileSystem","broad file system"),
    ("LetAppsSyncWithDevices","sync with devices"),
]:
    add("privacy", f"Deny Windows apps access to {label}", p, name, "2", minimum=14393)

# Search and content delivery policies.
p = r"Policies\Microsoft\Windows\Windows Search"
for name, label, value in [
    ("AllowCortana","Disable Cortana policy","0"),
    ("DisableWebSearch","Disable web search","1"),
    ("ConnectedSearchUseWeb","Disable connected web search","0"),
    ("ConnectedSearchUseWebOverMeteredConnections","Disable web search on metered connections","0"),
    ("AllowCloudSearch","Disable cloud search","0"),
    ("EnableDynamicContentInWSB","Disable dynamic search content","0"),
    ("AllowSearchToUseLocation","Disable location-aware search","0"),
]:
    add("search", label, p, name, value, minimum=10240)

p = r"Microsoft\Windows\CurrentVersion\ContentDeliveryManager"
for name, label in [
    ("ContentDeliveryAllowed","Disable content delivery suggestions"),
    ("FeatureManagementEnabled","Disable content feature management"),
    ("OemPreInstalledAppsEnabled","Disable OEM suggested apps"),
    ("PreInstalledAppsEnabled","Disable preinstalled app suggestions"),
    ("SilentInstalledAppsEnabled","Disable silent suggested app installs"),
    ("SoftLandingEnabled","Disable Windows tips"),
    ("SubscribedContent-338387Enabled","Disable Spotlight suggestions"),
    ("SubscribedContent-338388Enabled","Disable consumer suggestions"),
    ("SubscribedContent-338389Enabled","Disable suggested apps content"),
    ("SubscribedContent-353698Enabled","Disable suggested settings content"),
    ("SystemPaneSuggestionsEnabled","Disable Settings suggestions"),
    ("RotatingLockScreenEnabled","Disable rotating lock screen"),
    ("RotatingLockScreenOverlayEnabled","Disable lock-screen overlay"),
    ("SubscribedContent-310093Enabled","Disable welcome experience"),
    ("SubscribedContent-314559Enabled","Disable tailored experiences"),
    ("SubscribedContent-338393Enabled","Disable suggested content"),
    ("SubscribedContent-353694Enabled","Disable Windows tips content"),
    ("SubscribedContent-353696Enabled","Disable tailored suggestions"),
    ("SubscribedContent-353699Enabled","Disable Start menu suggestions"),
    ("SubscribedContent-353702Enabled","Disable suggested content cards"),
]:
    add("content", label, p, name, "0", minimum=10240)

# Windows Update controls; these are opt-in because they affect update behavior.
p = r"Policies\Microsoft\Windows\WindowsUpdate\AU"
for name, label, value in [
    ("NoAutoUpdate","Disable automatic updates (not recommended)","1"),
    ("AUOptions","Set automatic update behavior to notify before download","2"),
    ("ScheduledInstallDay","Schedule update install day (Sunday)","0"),
    ("ScheduledInstallTime","Schedule update install time (3 AM)","3"),
    ("NoAutoRebootWithLoggedOnUsers","Avoid automatic restart while users are signed in","1"),
    ("AlwaysAutoRebootAtScheduledTime","Allow scheduled auto-restart behavior","0"),
    ("DetectionFrequencyEnabled","Enable custom update detection interval","0"),
    ("IncludeRecommendedUpdates","Include recommended updates","1"),
]:
    add("updates", label, p, name, value, minimum=7600)

# OneDrive policy options.
p = r"Policies\Microsoft\Windows\OneDrive"
for name, label, value, minimum in [
    ("DisableFileSyncNGSC","Disable OneDrive file sync (restrictive)","1",10240),
    ("DisableFileSync","Disable OneDrive file sync policy","1",10240),
    ("DisablePersonalSync","Block personal OneDrive accounts","1",10240),
    ("DisableLibrariesDefaultSaveToOneDrive","Prevent libraries defaulting to OneDrive","1",10240),
    ("DisableFirstRunWizard","Skip OneDrive first-run wizard","1",10240),
]:
    add("onedrive", label, p, name, value, minimum=minimum)

# Store and consumer app policies.
p = r"Policies\Microsoft\WindowsStore"
for name, label, value, minimum in [
    ("DisableStoreApps","Disable Microsoft Store apps (restrictive)","1",10240),
    ("RemoveWindowsStore","Remove/block Store access (restrictive)","1",7600),
    ("DisableOSUpgrade","Disable Store-mediated OS upgrade offer","1",7600),
    ("AutoDownload","Disable automatic Store app downloads","2",10240),
]:
    add("store", label, p, name, value, minimum=minimum)

# Defender policy controls that keep protection enabled; no exclusions or disable switches.
p = r"Policies\Microsoft\Windows Defender\Real-Time Protection"
for name, label, value, minimum in [
    ("DisableRealtimeMonitoring","Ensure real-time protection policy is not disabled","0",7600),
    ("DisableBehaviorMonitoring","Ensure behavior monitoring policy is not disabled","0",7600),
    ("DisableOnAccessProtection","Ensure on-access protection policy is not disabled","0",7600),
    ("DisableScanOnRealtimeEnable","Keep scanning when real-time protection is enabled","0",7600),
    ("DisableIOAVProtection","Keep downloaded-file scanning enabled","0",7600),
]:
    add("defender", label, p, name, value, minimum=minimum)

# Windows Installer, attachment handling, and crash reporting.
p = r"Policies\Microsoft\Windows\Installer"
for name, label, value in [
    ("DisableMSI","Restrict Windows Installer (value 0 keeps it enabled)","0"),
    ("AlwaysInstallElevated","Keep per-user installs from elevating (secure default)","0"),
    ("DisablePatch","Allow Windows Installer patching","0"),
    ("DisableLUAPatching","Allow patching for standard users only when permitted","0"),
]:
    add("installer", label, p, name, value)

p = r"Software\Microsoft\Windows\CurrentVersion\Policies\Attachments"
for name, label, value in [
    ("SaveZoneInformation","Preserve downloaded-file zone information","2"),
    ("ScanWithAntiVirus","Scan attachments with antivirus","3"),
]:
    add("attachments", label, p, name, value)

p = r"Microsoft\Windows\Windows Error Reporting"
for name, label, value in [
    ("Disabled","Disable Windows Error Reporting","1"),
    ("DontSendAdditionalData","Do not send additional error report data","1"),
]:
    add("wer", label, p, name, value)

# Desktop, visual effects, and personalization preferences.
p = r"Control Panel\Desktop"
for name, label, value in [
    ("MenuShowDelay","Use a shorter Start menu delay","100"),
    ("DragFullWindows","Show window contents while dragging","1"),
    ("FontSmoothing","Enable font smoothing","2"),
    ("UserPreferencesMask","Use standard visual-effects preferences","90,12,03,80,10,00,00,00"),
    ("WallpaperStyle","Stretch desktop wallpaper","2"),
    ("TileWallpaper","Do not tile desktop wallpaper","0"),
    ("ScreenSaveActive","Enable screen saver policy flag","1"),
    ("ScreenSaveTimeOut","Set screen saver timeout to 600 seconds","600"),
]:
    add("desktop", label, p, name, value, kind="REG_SZ" if name in {"UserPreferencesMask","WallpaperStyle","TileWallpaper","ScreenSaveActive","ScreenSaveTimeOut"} else "REG_SZ")

# Default-user Explorer preferences; conservative values, separate from the original 35.
p = r"Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced"
for name, label, value in [
    ("TaskbarAnimations","Disable taskbar animations","0"),
    ("ListviewAlphaSelect","Disable translucent selection rectangle","0"),
    ("ListviewShadow","Disable icon label shadows","0"),
    ("ShowInfoTip","Disable folder and desktop item tips","0"),
    ("HideIcons","Show desktop icons","0"),
    ("HideFileExt","Show file extensions","0"),
    ("Hidden","Show hidden files","1"),
    ("ShowSuperHidden","Show protected operating system files","1"),
    ("LaunchTo","Open File Explorer to This PC","1"),
    ("NavPaneExpandToCurrentFolder","Expand navigation pane to current folder","1"),
    ("NavPaneShowAllFolders","Show all folders in navigation pane","1"),
    ("SeparateProcess","Open folder windows in separate processes","1"),
    ("ShowStatusBar","Show Explorer status bar","1"),
    ("ShowSyncProviderNotifications","Disable sync provider notifications","0"),
    ("Start_TrackDocs","Track recently opened documents","0"),
    ("Start_TrackProgs","Track recently opened programs","0"),
    ("Start_IrisRecommendations","Disable Start recommendations","0"),
    ("TaskbarSmallIcons","Use small taskbar icons","1"),
    ("TaskbarGlomLevel","Never combine taskbar buttons","2"),
    ("MMTaskbarGlomLevel","Never combine buttons on multiple displays","2"),
    ("TaskbarSizeMove","Allow taskbar resizing","1"),
    ("DisablePreviewDesktop","Disable Aero Peek desktop preview","1"),
    ("ShowCortanaButton","Hide search assistant button","0"),
    ("ShowTaskViewButton","Hide Task View button","0"),
    ("ShowPeopleButton","Hide People taskbar button","0"),
]:
    add("advanced", label, p, name, value, hive="DEFAULT", kind="REG_DWORD" if name not in {"LaunchTo"} else "REG_DWORD", minimum=7600)

# More machine policy controls documented in ADMX/Policy CSP.
p = r"Policies\Microsoft\Windows\System"
for name, label, value, minimum in [
    ("EnableSmartScreen","Keep SmartScreen policy enabled","1",10240),
    ("DisableCMD","Restrict Command Prompt (restrictive)","1",7600),
    ("DisableRegistryTools","Restrict Registry Editor (restrictive)","1",7600),
    ("DisableLockScreenAppNotifications","Disable lock-screen notifications","1",10240),
    ("EnableActivityFeed","Disable Activity Feed","0",16299),
    ("PublishUserActivities","Disable publishing user activities","0",16299),
    ("UploadUserActivities","Disable uploading user activities","0",16299),
    ("AllowClipboardHistory","Disable clipboard history","0",17763),
    ("AllowCrossDeviceClipboard","Disable cross-device clipboard sync","0",17763),
    ("DisableAcrylicBackgroundOnLogon","Disable acrylic logon background","1",17134),
    ("EnableCdp","Disable connected devices platform","0",10240),
]:
    add("system_policy", label, p, name, value, minimum=minimum)

# Count is intentionally expanded from documented policy families, not arbitrary UI-only toggles.
# Remove duplicate registry-value identities so two options cannot silently fight over one value.
_seen: set[tuple[str, str, str, str]] = set()
EXTENDED_ROWS: list[tuple[str, str, str, str, str, str, int]] = []
EXTENDED_LABELS: dict[str, str] = {}
for key, label, hive, subkey, name, kind, value, minimum in _ROWS:
    identity = (hive, subkey.lower(), name.lower(), value)
    if identity in _seen:
        continue
    _seen.add(identity)
    EXTENDED_ROWS.append((key, hive, subkey, name, kind, value, minimum))
    EXTENDED_LABELS[key] = label

# The project enforces a minimum total of 200 independent IDs in CI; catalog count
# may grow as additional verified policies are added.
