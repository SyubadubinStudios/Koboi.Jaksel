#!/bin/bash
# Installs the .dmg the way a player would, starts the game and takes a picture: smoke.sh <file.dmg> <output folder>
set -euo pipefail
dmg=$1 out=$2; mkdir -p "$out"
export KOBOI_DATA="$out/data"
mount=$(hdiutil attach "$dmg" -nobrowse | grep -o '/Volumes/.*')
cp -R "$mount/Koboi Jaksel.app" /Applications/
hdiutil detach "$mount" -quiet
codesign --verify --strict "/Applications/Koboi Jaksel.app"
"/Applications/Koboi Jaksel.app/Contents/MacOS/KoboiJaksel.Desktop" > "$out/log.txt" 2>&1 & pid=$!
# GitHub's Intel Macs list a virtual GPU, but WebKit loses every WebGL context on them, even an empty page's.
# There the picture shows the "graphics could not start" panel, which only proves that the app itself opens.
system_profiler SPDisplaysDataType > "$out/gpu.txt"
sleep 25
screencapture -x "$out/menu.png" || echo "no screen to capture"
if ! kill -0 $pid; then echo "the game stopped"; cat "$out/log.txt"; exit 1; fi
kill $pid
rm -rf "/Applications/Koboi Jaksel.app"
