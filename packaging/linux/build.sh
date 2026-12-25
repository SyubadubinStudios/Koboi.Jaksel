#!/bin/bash
# Builds a .deb and a portable .tar.gz: packaging/linux/build.sh <x64|arm64> [version]. Needs the .NET SDK, Node.js and dpkg-deb.
set -euo pipefail
arch=$1 version=${2:-1.0.0}
case $arch in x64) deb=amd64 ;; arm64) deb=arm64 ;; *) echo "unknown architecture: $arch" >&2; exit 1 ;; esac
root=$(cd "$(dirname "$0")/../.." && pwd)
stage="$root/artifacts/linux-$arch" out="$root/artifacts/installers"
rm -rf "$stage"; mkdir -p "$stage/deb/DEBIAN" "$stage/deb/opt/koboi-jaksel" "$stage/deb/usr/bin" "$stage/deb/usr/share/applications" "$stage/deb/usr/share/icons/hicolor/256x256/apps" "$stage/deb/usr/share/doc/koboi-jaksel" "$out"
app="$stage/deb/opt/koboi-jaksel"
dotnet publish "$root/src/KoboiJaksel.Photino" -c Release -r "linux-$arch" --self-contained -p:Version="$version" -p:DebugType=none -o "$app" -nologo -v q
chmod 755 "$app/KoboiJaksel.Desktop"
ln -s /opt/koboi-jaksel/KoboiJaksel.Desktop "$stage/deb/usr/bin/koboi-jaksel"
cp "$root/packaging/linux/koboi-jaksel.desktop" "$stage/deb/usr/share/applications/"
cp "$root/packaging/linux/koboi-jaksel.png" "$stage/deb/usr/share/icons/hicolor/256x256/apps/"
cp "$root/LICENSE" "$stage/deb/usr/share/doc/koboi-jaksel/copyright"
cp "$root/THIRD-PARTY-NOTICES.md" "$stage/deb/usr/share/doc/koboi-jaksel/"
cat > "$stage/deb/DEBIAN/control" <<EOF
Package: koboi-jaksel
Version: $version
Architecture: $deb
Maintainer: Syubadubin Studios <syubadubinstudios@users.noreply.github.com>
Section: games
Priority: optional
Installed-Size: $(du -sk "$app" | cut -f1)
Depends: libc6, libgcc-s1, libstdc++6, libwebkit2gtk-4.1-0, libgtk-3-0t64 | libgtk-3-0, libnotify4, libssl3t64 | libssl3, gstreamer1.0-plugins-good, ca-certificates
Homepage: https://github.com/SyubadubinStudios/Koboi.Jaksel
Description: Light-gun shooter set in a very strange Indonesia
 First-person, on-rails arcade shooter with action, comedy, horror and
 Nusantara mythology. Made by Ariana Mischa Fadhila and Raihanna Feyza
 Jasmine of Syubadubin Studios.
EOF
dpkg-deb --root-owner-group --build "$stage/deb" "$out/koboi-jaksel_${version}_$deb.deb" > /dev/null
tar -C "$stage/deb/opt" --owner=0 --group=0 -czf "$out/KoboiJaksel-$version-linux-$arch.tar.gz" koboi-jaksel
ls -lh "$out/"*linux* "$out/"*.deb
