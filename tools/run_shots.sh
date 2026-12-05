#!/usr/bin/env bash
# Load one generated world in the real game and photograph it.
#   run_shots.sh old|new <shots-file> <out-dir>
# Starts Xvfb, a Forge 1.12.2 server with the pack's mods, and a client (software OpenGL) that joins it;
# then moves the spectator camera from the server console and grabs frames off the virtual display.
# Shots file lines:  name  feet_x feet_y feet_z  yaw pitch  time_of_day
set -u
kind="$1"; shots="$(readlink -f "$2")"; out="$3"
base=/tmp/explore/mc
srv="$base/srv_$kind"; cl="$base/cl_$kind"
J8=/usr/lib/jvm/java-8-openjdk-amd64/jre/bin/java
port="$(grep '^server-port=' "$srv/server.properties" | cut -d= -f2)"
if [ "$kind" = old ]; then disp=":98"; else disp=":99"; fi
mkdir -p "$out"
xvfb_pid=""; server_pid=""; client_pid=""
cleanup() {
  [ -n "$client_pid" ] && pkill -f "gameDir $cl" 2>/dev/null
  [ -n "$client_pid" ] && kill "$client_pid" 2>/dev/null
  [ -n "$server_pid" ] && kill "$server_pid" 2>/dev/null
  [ -n "$xvfb_pid" ] && kill "$xvfb_pid" 2>/dev/null
}
trap cleanup EXIT

Xvfb "$disp" -screen 0 1280x720x24 -nolisten tcp >"$base/xvfb_$kind.log" 2>&1 &
xvfb_pid=$!
cd "$srv" || exit 1
rm -f cmd.fifo server.log; mkfifo cmd.fifo
exec 3<>cmd.fifo
"$J8" -Xmx1536M -Dfml.queryResult=confirm -jar forge.jar nogui <&3 >server.log 2>&1 &
server_pid=$!
for i in $(seq 1 150); do grep -q 'Done (' server.log 2>/dev/null && break; sleep 1; done
grep -q 'Done (' server.log || { echo "server did not start"; tail -5 server.log; exit 2; }
echo "server up after ${i}s"

DISPLAY="$disp" LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=llvmpipe /tmp/explore/venv/bin/portablemc --main-dir "$base/main" start \
  --mc-dir "$cl" --jvm "$J8" --resolution 1280x720 -u NZViewer --join-server 127.0.0.1 --join-server-port "$port" \
  forge::1.12.2-14.23.5.2860 >"$cl/client.log" 2>&1 &
client_pid=$!
for i in $(seq 1 300); do grep -q 'NZViewer joined the game' server.log && break; sleep 1; done
grep -q 'NZViewer joined the game' server.log || { echo "client did not join"; tail -c 600 "$cl/client.log"; exit 3; }
echo "client joined after ${i}s"

say() { echo "$1" >&3; }
say "gamerule sendCommandFeedback false"
say "gamemode 3 NZViewer"
sleep "${NZ_SETTLE:-14}"
while read -r name x y z yaw pitch tod; do
  case "$name" in ''|\#*) continue;; esac
  say "time set $tod"
  say "tp NZViewer $x $y $z $yaw $pitch"
  sleep "${NZ_WAIT:-3}"
  ffmpeg -nostdin -v error -y -f x11grab -draw_mouse 0 -video_size 1280x720 -i "$disp" -frames:v 1 "$out/${kind}_$name.png" && echo "shot $name"
done < "$shots"
say "time set 6000"
say "save-all"
sleep 3
say "stop"
for i in $(seq 1 40); do kill -0 "$server_pid" 2>/dev/null || break; sleep 1; done
echo "server stopped: $(grep -c 'Stopping server' server.log) | errors in server log: $(grep -cE 'ERROR|Exception' server.log) | client errors: $(grep -cE 'Exception' "$cl/client.log")"
