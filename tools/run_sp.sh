#!/usr/bin/env bash
# Single-player check: open a generated world the way a player would (Singleplayer -> select -> Play)
# and grab a frame. Proves level.dat (registry snapshot + Player tag) loads in the integrated server.
#   run_sp.sh old|new <out.png>
# Every step also saves a numbered frame next to <out.png> so a failed run shows where it stopped.
set -u
kind="$1"; out="$2"
base=/tmp/explore/mc
cl="$base/cl_$kind"
J8=/usr/lib/jvm/java-8-openjdk-amd64/jre/bin/java
if [ "$kind" = old ]; then disp=":96"; world=/tmp/explore/out/NZ_style_OLD_ChiselsAndBits; else disp=":97"; world=/tmp/explore/out/NZ_style_NEW_LittleTiles; fi
# NZ_WORLDS points at another folder holding the two world folders, e.g. the unpacked hand-over zip
[ -n "${NZ_WORLDS:-}" ] && world="$NZ_WORLDS/$(basename "$world")"
rm -rf "$cl/saves"; mkdir -p "$cl/saves"; cp -r "$world" "$cl/saves/"
# show the scene the way a player sees it on first load
sed -i 's/^fov:.*/fov:0.0/; s/^chatVisibility:.*/chatVisibility:0/' "$cl/options.txt"
xvfb_pid=""; client_pid=""
cleanup() {
  pkill -f "gameDir $cl" 2>/dev/null
  [ -n "$client_pid" ] && kill "$client_pid" 2>/dev/null
  [ -n "$xvfb_pid" ] && kill "$xvfb_pid" 2>/dev/null
}
trap cleanup EXIT
snap() { ffmpeg -nostdin -v error -y -f x11grab -draw_mouse 0 -video_size 1280x720 -i "$disp" -frames:v 1 "$1"; }
stem="${out%.png}"
Xvfb "$disp" -screen 0 1280x720x24 -nolisten tcp >"$base/xvfb_sp_$kind.log" 2>&1 &
xvfb_pid=$!
sleep 1
DISPLAY="$disp" LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=llvmpipe /tmp/explore/venv/bin/portablemc --main-dir "$base/main" start \
  --mc-dir "$cl" --jvm "$J8" --resolution 1280x720 -u NZViewer forge::1.12.2-14.23.5.2860 >"$cl/client_sp.log" 2>&1 &
client_pid=$!
for i in $(seq 1 300); do grep -q 'Forge Mod Loader has successfully loaded' "$cl/client_sp.log" 2>/dev/null && break; sleep 1; done
echo "mods loaded after ${i}s"
sleep 12
export DISPLAY="$disp"
snap "${stem}_0_first.png"
# Flat Colored Blocks (old pack) opens a one-time notice before the title screen. Its Ok button sits
# below every title-screen button, so this click does nothing when the notice is absent.
xdotool mousemove 640 571 click 1
sleep 3
snap "${stem}_1_menu.png"
xdotool mousemove 640 296 click 1          # Singleplayer
sleep 3
snap "${stem}_2_list.png"
xdotool mousemove 640 104 click 1          # first (only) world in the list
sleep 1
snap "${stem}_3_selected.png"
xdotool mousemove 482 636 click 1          # Play Selected World
sleep 6
snap "${stem}_4_afterplay.png"
for i in $(seq 1 150); do grep -q 'NZViewer joined the game' "$cl/client_sp.log" && break; sleep 1; done
grep -q 'NZViewer joined the game' "$cl/client_sp.log" && echo "single-player world loaded after ${i}s" || echo "world did NOT load"
sleep "${NZ_SETTLE:-16}"
snap "${stem}_5_hud.png"
xdotool key F1 2>/dev/null
sleep 2
snap "$out" && echo "frame saved"
grep -E 'logged in with entity id|Preparing spawn area|issing|confirm|backup' "$cl/client_sp.log" | tail -8 | cut -c1-220
echo "exceptions in client log: $(grep -c 'Exception' "$cl/client_sp.log")"
