#!/bin/bash
# Builds a .dmg: packaging/macos/build.sh <arm64|x64> [version]. Run on a Mac with the .NET SDK and Node.js.
set -euo pipefail
arch=$1 version=${2:-1.0.0}
root=$(cd "$(dirname "$0")/../.." && pwd)
stage="$root/artifacts/osx-$arch" app="$root/artifacts/osx-$arch/Koboi Jaksel.app"
code="$app/Contents/MacOS" data="$app/Contents/Resources"
rm -rf "$stage"; mkdir -p "$code" "$data" "$root/artifacts/installers"
dotnet publish "$root/src/KoboiJaksel.Photino" -c Release -r "osx-$arch" --self-contained -p:Version="$version" -p:DebugType=none -o "$code" -nologo -v q

# codesign treats every folder below MacOS as code and rejects names with dots, so folders live in Resources.
for dir in "$code"/*/; do
  name=$(basename "$dir")
  mv "$code/$name" "$data/$name"
  ln -s "../Resources/$name" "$code/$name"
done
cp "$root/packaging/macos/KoboiJaksel.icns" "$root/LICENSE" "$root/THIRD-PARTY-NOTICES.md" "$data/"
sed "s/@VERSION@/$version/g" "$root/packaging/macos/Info.plist" > "$app/Contents/Info.plist"

# Ad-hoc signature: Apple silicon refuses to run unsigned code. This is not notarisation, so macOS still warns once.
find "$code" -type f ! -name KoboiJaksel.Desktop -print0 | xargs -0 codesign --force --timestamp=none --sign -
codesign --force --timestamp=none --sign - "$app"
codesign --verify --strict --verbose "$app"

ln -s /Applications "$stage/Applications"
hdiutil create -volname "Koboi Jaksel" -srcfolder "$stage" -ov -format UDZO "$root/artifacts/installers/KoboiJaksel-$version-macos-$arch.dmg" -quiet
ls -lh "$root/artifacts/installers/"*macos*
