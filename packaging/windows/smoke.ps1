# Installs silently, starts the game, takes a picture and uninstalls: smoke.ps1 -Setup <setup.exe> -Out <folder>
param([Parameter(Mandatory)][string]$Setup, [Parameter(Mandatory)][string]$Out)
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force $Out | Out-Null
$Out = (Resolve-Path $Out).Path
$dir = Join-Path $Out 'installed'
$p = Start-Process $Setup -ArgumentList "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /CURRENTUSER /DIR=`"$dir`"" -Wait -PassThru
if ($p.ExitCode) { throw "setup returned $($p.ExitCode)" }
$env:KOBOI_DATA = Join-Path $Out 'data'
$game = Start-Process "$dir\KoboiJaksel.exe" -PassThru
Start-Sleep 25
Add-Type -AssemblyName System.Drawing
Add-Type 'using System; using System.Runtime.InteropServices;
public static class Win { public struct Rect { public int L, T, R, B; }
[DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out Rect r);
[DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint flags); }'
$game.Refresh()
if ($game.HasExited) { throw 'the game stopped' }
$r = New-Object Win+Rect
[void][Win]::GetWindowRect($game.MainWindowHandle, [ref]$r)
$bitmap = New-Object Drawing.Bitmap ($r.R - $r.L), ($r.B - $r.T)
$g = [Drawing.Graphics]::FromImage($bitmap)
$dc = $g.GetHdc(); [void][Win]::PrintWindow($game.MainWindowHandle, $dc, 2); $g.ReleaseHdc($dc)
$bitmap.Save((Join-Path $Out 'menu.png'))
[void]$game.CloseMainWindow()
if (-not $game.WaitForExit(6000)) { Stop-Process -Id $game.Id }
$u = Start-Process "$dir\unins000.exe" -ArgumentList '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART' -Wait -PassThru
Start-Sleep 3
if ($u.ExitCode -or (Test-Path "$dir\KoboiJaksel.exe")) { throw 'uninstall failed' }
'installed, ran and uninstalled'
