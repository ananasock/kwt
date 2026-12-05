#!/usr/bin/env bash
# Prepare a throw-away Forge 1.12.2 server + client instance for one of the two generated worlds.
#   setup_instance.sh old|new
set -euo pipefail
kind="$1"
base=/tmp/explore/mc
srv="$base/srv_$kind"
cl="$base/cl_$kind"
rm -rf "$srv" "$cl"
mkdir -p "$srv/mods" "$cl/mods" "$cl/resourcepacks"
ln -s "$base/server_base/forge-1.12.2-14.23.5.2860.jar" "$srv/forge.jar"
ln -s "$base/server_base/minecraft_server.1.12.2.jar" "$srv/minecraft_server.1.12.2.jar"
ln -s "$base/server_base/libraries" "$srv/libraries"
if [ "$kind" = old ]; then
  mods="/tmp/explore/infected/INFECTED_v1.1 (DISCORD)/РЕСУРСЫ/mods"
  world=/tmp/explore/out/NZ_style_OLD_ChiselsAndBits
  # everything the pack ships except the client-only extras (OptiFine, voice chat, sound filters)
  for j in ChiselAndBits.jar blockbuster-2.6-1.12.2.jar chameleon-1.2.1.jar flatcoloredblocks-mc1.12-6.8.jar \
           infected_0.7.jar mappet-0.3.1-1.12.2.jar mclib-2.4.1-1.12.2.jar metamorph-1.3.1-1.12.2.jar nashorn.jar; do
    cp "$mods/$j" "$srv/mods/"; cp "$mods/$j" "$cl/mods/"
  done
  port=25565
else
  mods=/tmp/explore/ghost/GhostREMONT_v0.3.1/.minecraft/mods
  world=/tmp/explore/out/NZ_style_NEW_LittleTiles
  for j in '!mixinbooter-8.9.jar' CTM-MC1.12.2-1.0.2.31.jar Chisel-MC1.12.2-1.0.2.45.jar CreativeCore_v1.10.71_mc1.12.2.jar \
           LittleTiles_v1.5.87_mc1.12.2.jar blockbuster-2.7.1-1.12.2.jar chameleon-1.2.3.jar gr_v0.3.jar \
           mappet-0.9-1.12.2.jar mappetExtras-1.4.3-nz-1.12.2.jar mclib-2.4.3-1.12.2.jar metamorph-1.4-1.12.2.jar nashorn.jar; do
    cp "$mods/$j" "$srv/mods/"; cp "$mods/$j" "$cl/mods/"
  done
  port=25566
fi
cp -r "$world" "$srv/world"
echo "eula=true" > "$srv/eula.txt"
cat > "$srv/server.properties" <<EOF
online-mode=false
level-name=world
server-port=$port
spawn-protection=0
gamemode=1
allow-flight=true
max-tick-time=-1
view-distance=6
difficulty=0
spawn-monsters=false
spawn-animals=false
spawn-npcs=false
snooper-enabled=false
network-compression-threshold=-1
motd=nz style test
EOF
cat > "$cl/options.txt" <<EOF
fov:${NZ_FOV:--0.75}
gamma:1.0
renderDistance:6
guiScale:2
particles:2
bobView:false
maxFps:60
fboEnable:true
fancyGraphics:true
ao:2
renderClouds:false
resourcePacks:[]
lang:en_us
chatVisibility:2
pauseOnLostFocus:false
enableVsync:false
tutorialStep:none
soundCategory_master:0.0
useVbo:true
mipmapLevels:0
EOF
rm -f "$srv/cmd.fifo"; mkfifo "$srv/cmd.fifo"
echo "instance $kind ready: $(ls "$srv/mods" | wc -l) mods, world $(du -sh "$srv/world" | cut -f1), port $port"
