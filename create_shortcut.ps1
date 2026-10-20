$desktop = [System.Environment]::GetFolderPath('Desktop')
$wsh = New-Object -ComObject WScript.Shell

$exePath = Join-Path $PSScriptRoot "ReClip.exe"
$pywPath = Join-Path $PSScriptRoot "reclip_app.pyw"
$venvPyw = Join-Path $PSScriptRoot "venv\Scripts\pythonw.exe"
$iconPath = Join-Path $PSScriptRoot "static\icon.ico"

if (Test-Path $exePath) {
    $target = $exePath
    $args = ""
} elseif (Test-Path $venvPyw) {
    $target = $venvPyw
    $args = "`"$pywPath`""
} else {
    $target = "pythonw.exe"
    $args = "`"$pywPath`""
}

# Desktop shortcut
$shortcutPath = Join-Path $desktop "ReClip.lnk"
$shortcut = $wsh.CreateShortcut($shortcutPath)
$shortcut.TargetPath = $target
if ($args) { $shortcut.Arguments = $args }
$shortcut.WorkingDirectory = $PSScriptRoot
if (Test-Path $iconPath) { $shortcut.IconLocation = "$iconPath,0" }
$shortcut.Description = "ReClip - Media Downloader Control Panel"
$shortcut.Save()

# Project folder shortcut
$projShortcutPath = Join-Path $PSScriptRoot "ReClip.lnk"
$projShortcut = $wsh.CreateShortcut($projShortcutPath)
$projShortcut.TargetPath = $target
if ($args) { $projShortcut.Arguments = $args }
$projShortcut.WorkingDirectory = $PSScriptRoot
if (Test-Path $iconPath) { $projShortcut.IconLocation = "$iconPath,0" }
$projShortcut.Description = "ReClip - Media Downloader Control Panel"
$projShortcut.Save()

Write-Output "Acceso directo actualizado en: $shortcutPath y $projShortcutPath"
