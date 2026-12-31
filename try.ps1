# Installs, updates and removes DSnakes Browse on a throwaway Windows.
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
New-Item -ItemType Directory shots -Force | Out-Null
$old = (Resolve-Path "DSnakes-Browse-Setup-0.1.2.exe").Path
$new = (Resolve-Path "DSnakes-Browse-Setup-0.1.7.exe").Path
$bad = 0
function Check($ok, $what) { if ($ok) { Write-Host "ok    $what" } else { Write-Host "BAD   $what"; $script:bad++ } }
function Shot($name) {
  $b = [System.Windows.Forms.SystemInformation]::VirtualScreen
  $i = New-Object System.Drawing.Bitmap $b.Width, $b.Height
  $g = [System.Drawing.Graphics]::FromImage($i); $g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
  $i.Save((Join-Path (Resolve-Path shots) "$name.png"))
}
function Setup($exe, $dir) { (Start-Process $exe "/S /D=$dir" -Wait -PassThru).ExitCode }
function Running($dir) { @(Get-CimInstance Win32_Process -Filter "Name='firefox.exe'" | Where-Object { $_.ExecutablePath -like "$dir\*" }) }
function Window($dir, $seconds = 60) {
  foreach ($n in 1..$seconds) {
    foreach ($p in (Running $dir)) {
      $w = Get-Process -Id $p.ProcessId -ErrorAction SilentlyContinue
      if ($w -and $w.MainWindowHandle -ne 0 -and $w.MainWindowTitle) { return $w }
    }
    Start-Sleep 1
  }
}
function Open($dir, $profile) { Start-Process "$dir\dsnakes-browse.exe" "--profile `"$profile`" about:license"; Window $dir }
function CloseAll($dir) {
  $w = Window $dir 2; if ($w) { [void]$w.CloseMainWindow() }
  foreach ($n in 1..40) { if (-not (Running $dir)) { return $true }; Start-Sleep 1 }
  Running $dir | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }; Start-Sleep 3; return $false
}
function Shown { (Get-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\DSnakes Browse" -ErrorAction SilentlyContinue).DisplayVersion }

$dir = "$env:LOCALAPPDATA\Programs\DSnakes Browse"
Check ((Setup $new $dir) -eq 0 -and (Shown) -eq "0.1.7") "0.1.7 installs"
Write-Host "Windows speaks: $((Get-UICulture).Name)"
function Try-Language($name, $exe, $code, $first) {
  $profile = "$env:RUNNER_TEMP\lang $name"; New-Item -ItemType Directory $profile | Out-Null
  if ($first) { Start-Process "$dir\dsnakes-browse.exe" "--profile `"$profile`" about:dsnakes"; [void](Window $dir); Start-Sleep 8; [void](CloseAll $dir) }
  [IO.File]::WriteAllText("$profile\user.js", "user_pref(`"intl.locale.requested`", `"$code`");`n")
  Start-Process "$dir\$exe" "--profile `"$profile`" about:dsnakes"
  $w = Window $dir; Start-Sleep 9; Shot "lang-$name"
  $title = (Window $dir 3).MainWindowTitle
  Write-Host "      profile files: $((Get-ChildItem $profile).Count), title: $title"
  [void](CloseAll $dir)
  Get-Content "$profile\prefs.js" -ErrorAction SilentlyContinue | Select-String "intl.locale" | ForEach-Object { Write-Host "      $_" }
}
pip install -q marionette_driver 2>&1 | Out-Null
$profile = "$env:RUNNER_TEMP\chosen"; New-Item -ItemType Directory $profile | Out-Null
python lang.py "$dir\dsnakes-browse.exe" $profile
Check ($LASTEXITCODE -eq 0) "a language chosen in the settings, after its restart"
Shot "chosen-fr"; [void](CloseAll $dir)
Set-WinUserLanguageList nl-NL -Force
$profile = "$env:RUNNER_TEMP\windows-nl"; New-Item -ItemType Directory $profile | Out-Null
Start-Process "$dir\dsnakes-browse.exe" "--profile `"$profile`" about:dsnakes"
$w = Window $dir; Start-Sleep 9; $t = (Window $dir 3).MainWindowTitle; Shot "windows-nl"
Check ($t -like "*Instellingen*") "it follows a Dutch Windows: $t"
[void](CloseAll $dir)
Write-Host "`n$bad wrong"; exit [int]($bad -gt 0)
