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
# The runtime's own signatures come off first, because codesign rejects one whose two timestamps disagree.
sign() { codesign --force --timestamp=none --sign - "$1" || { echo "could not sign $1" >&2; exit 1; }; }
while IFS= read -r -d '' file; do
  if codesign --display "$file" > /dev/null 2>&1; then
    codesign --remove-signature "$file" || echo "kept the old signature of $file" >&2
  fi
  sign "$file"
done < <(find "$code" -type f ! -name KoboiJaksel.Desktop -print0)
sign "$app"
codesign --verify --strict --verbose "$app"

ln -s /Applications "$stage/Applications"
hdiutil create -volname "Koboi Jaksel" -srcfolder "$stage" -ov -format UDZO "$root/artifacts/installers/KoboiJaksel-$version-macos-$arch.dmg" -quiet
ls -lh "$root/artifacts/installers/"*macos*
