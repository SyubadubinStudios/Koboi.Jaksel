# Builds the Windows installer: powershell -File packaging/windows/build.ps1 [-Version 1.0.0]
# Needs the .NET SDK, Node.js and Inno Setup 6.
param([string]$Version = '1.0.0')
$ErrorActionPreference = 'Stop'
$root = Resolve-Path "$PSScriptRoot\..\.."
$out = "$root\artifacts\win-x64"
if (Test-Path $out) { Remove-Item $out -Recurse -Force }
dotnet publish "$root\src\KoboiJaksel.WPF" -c Release -r win-x64 --self-contained -p:Version=$Version -p:DebugType=none -o $out -nologo -v q
if ($LASTEXITCODE) { throw 'publish failed' }
Copy-Item "$root\LICENSE", "$root\THIRD-PARTY-NOTICES.md" $out
$iscc = @("$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe", "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe", "$env:ProgramFiles\Inno Setup 6\ISCC.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $iscc) { throw 'Inno Setup 6 is not installed: https://jrsoftware.org/isdl.php' }
& $iscc /Qp "/DAppVersion=$Version" "/DSource=$out" "$PSScriptRoot\koboi-jaksel.iss"
if ($LASTEXITCODE) { throw 'Inno Setup failed' }
Get-ChildItem "$root\artifacts\installers\*windows*" | Select-Object Name, Length
