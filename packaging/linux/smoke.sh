#!/bin/bash
# Installs the .deb, starts the game on a virtual screen, opens level 1 and takes pictures: smoke.sh <file.deb> <output folder>
# Needs xvfb, xdotool and imagemagick.
set -euo pipefail
deb=$(realpath "$1") out=$2; mkdir -p "$out"; out=$(realpath "$out")
sudo apt-get install -y "$deb" > "$out/apt.txt"
export KOBOI_DATA="$out/data" DISPLAY=:77 LIBGL_ALWAYS_SOFTWARE=1
Xvfb :77 -screen 0 1280x760x24 > /dev/null 2>&1 & screen=$!
trap 'kill $screen' EXIT
sleep 2
koboi-jaksel > "$out/log.txt" 2>&1 & pid=$!
sleep 20
import -window root "$out/menu.png"
xdotool key Return; sleep 4
import -window root "$out/map.png"
xdotool key Return; sleep 25
import -window root "$out/mission.png"
if ! kill -0 $pid; then echo "the game stopped"; cat "$out/log.txt"; exit 1; fi
kill $pid
sudo apt-get remove -y koboi-jaksel >> "$out/apt.txt"
