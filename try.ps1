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

foreach ($dir in "$env:LOCALAPPDATA\Programs\DSnakes Browse", "C:\Users\Łukasz Zoë\AppData\Local\Programs\DSnakes Browse") {
  Write-Host "`n=== $dir"
  $tag = if ($dir -like "*ukasz*") { "letters" } else { "normal" }
  $profile = "$env:RUNNER_TEMP\profile $tag ł"; New-Item -ItemType Directory $profile | Out-Null

  Check ((Setup $old $dir) -eq 0 -and (Shown) -eq "0.1.2") "0.1.2 installs"
  $w = Open $dir $profile; Check $w "0.1.2 opens a window: $($w.MainWindowTitle)"
  Check ((Setup $new $dir) -eq 3 -and (Shown) -eq "0.1.2") "0.1.7 is refused while the browser is open"
  Shot "$tag-old"
  $helper = "$env:RUNNER_TEMP\update $tag ł"; New-Item -ItemType Directory $helper | Out-Null
  Copy-Item "$dir\dsnakes-browse.exe" "$helper\dsnakes-update.exe"; Copy-Item $new $helper
  $main = (Running $dir | Where-Object { $_.CommandLine -notlike "*-contentproc*" } | Select-Object -First 1).ProcessId
  $before = Get-Date
  $sum = (Get-FileHash $new).Hash.ToLower()
  $line = "--run-update `"$dir`" `"$helper\$(Split-Path $new -Leaf)`" $sum $main `"$profile`" `"$profile`" `"$helper\result`""
  $h = Start-Process "$helper\dsnakes-update.exe" $line -PassThru
  Start-Sleep 3; $w = Window $dir 2; if ($w) { [void]$w.CloseMainWindow() }
  foreach ($n in 1..180) { if (Test-Path "$helper\result") { break }; Start-Sleep 1 }
  $said = Get-Content "$helper\result" -ErrorAction SilentlyContinue
  Check ($said -eq "ok" -and (Shown) -eq "0.1.7") "0.1.2 updates itself to 0.1.7: $said, $([int]((Get-Date) - $before).TotalSeconds) seconds, now $(Shown)"
  $w = Window $dir; Check ($w -and $w.StartTime -gt $before) "and starts again: $($w.MainWindowTitle)"
  Start-Sleep 6; Shot "$tag-self-update-from-old"
  foreach ($n in 1..60) { if (Test-Path "$profile\dsnakes-ads.txt") { break }; Start-Sleep 1 }
  $rules = @(Get-Content "$profile\dsnakes-ads.txt" -ErrorAction SilentlyContinue).Count
  Check ($rules -gt 10000) "the list of ads arrived: $rules lines"
  Check (CloseAll $dir) "0.1.7 closes"

  Check ((Setup $new $dir) -eq 0 -and (Shown) -eq "0.1.7") "0.1.7 installs over itself"
  Check (-not (Test-Path "$dir\update.new") -and -not (Test-Path "$dir\update.old") -and -not (Test-Path "$dir\update.state")) "nothing left of the update"
  $w = Open $dir $profile; Check $w "0.1.7 opens a window: $($w.MainWindowTitle)"
  Start-Sleep 5; Shot "$tag-after-update"

  # The browser's own update: its helper waits for the browser to close,
  # installs, and starts it again with the same profile.
  $helper = "$env:RUNNER_TEMP\again $tag ł"; New-Item -ItemType Directory $helper | Out-Null
  Copy-Item "$dir\dsnakes-browse.exe" "$helper\dsnakes-update.exe"; Copy-Item $new $helper
  $main = (Running $dir | Where-Object { $_.CommandLine -notlike "*-contentproc*" } | Select-Object -First 1).ProcessId
  $before = Get-Date
  $sum = (Get-FileHash $new).Hash.ToLower()
  $line = "--run-update `"$dir`" `"$helper\$(Split-Path $new -Leaf)`" $sum $main `"$profile`" `"$profile`" `"$helper\result`""
  $h = Start-Process "$helper\dsnakes-update.exe" $line -PassThru
  Start-Sleep 3; $w = Window $dir 2; if ($w) { [void]$w.CloseMainWindow() }
  foreach ($n in 1..180) { if (Test-Path "$helper\result") { break }; Start-Sleep 1 }
  $said = Get-Content "$helper\result" -ErrorAction SilentlyContinue
  Check ($said -eq "ok") "the helper updates after the browser closed: $said, $([int]((Get-Date) - $before).TotalSeconds) seconds"
  $w = Window $dir; Check ($w -and $w.StartTime -gt $before) "and starts the browser again: $($w.MainWindowTitle)"
  $cmd = Running $dir | Where-Object { $_.CommandLine -notlike "*-contentproc*" } | Select-Object -First 1
  Check ((Get-ChildItem $profile -Filter "parent.lock" -Force) -ne $null) "with the same profile"
  Start-Sleep 5; Shot "$tag-after-self-update"
  Check (CloseAll $dir) "it closes"

  # A changed installer must not run
  Add-Content "$helper\$(Split-Path $new -Leaf)" "x"; Remove-Item "$helper\result"
  # Not -Wait: that would also wait for the browser it starts again
  $h = Start-Process "$helper\dsnakes-update.exe" ($line -replace " $main ", " 999999 ") -PassThru; [void]$h.WaitForExit(90000)
  Check ((Get-Content "$helper\result") -eq "changed") "a changed installer is refused"
  $w = Window $dir; Check $w "and the browser starts anyway"
  [void](CloseAll $dir)

  # firefox.exe in our folder, started by hand, has to open our browser. In Polish.
  Set-Content "$profile\user.js" 'user_pref("intl.locale.requested", "pl");'
  Start-Process "$dir\firefox.exe" "--profile `"$profile`" about:dsnakes"
  $w = Window $dir; Check ($w -and $w.MainWindowTitle -like "*DSnakes Browse*") "firefox.exe opens DSnakes Browse: $($w.MainWindowTitle)"
  Start-Sleep 8; Shot "$tag-firefox-exe-polish"
  Check (CloseAll $dir) "it closes too"

  Start-Process "$dir\uninstall.exe" "/S _?=$dir" -Wait
  $left = (Get-ChildItem $dir -Recurse -File -ErrorAction SilentlyContinue | ForEach-Object Name) -join " "
  Check (-not (Shown) -and ($left -replace "uninstall.exe", "").Trim() -eq "") "removing leaves nothing: $left"
}
Write-Host "`n$bad wrong"; exit [int]($bad -gt 0)
