#!/usr/bin/env bash
# Assemble the hand-over zip: both worlds (with list icons), screenshots, README and the generator scripts.
set -euo pipefail
pk=/tmp/explore/package
root="$pk/NZ_style_old_vs_new"
zip_out=/tmp/hoplite/workspace/.hoplite/artifacts/NZ_style_old_vs_new.zip
rm -rf "$root" "$zip_out"
mkdir -p "$root/worlds" "$root/screenshots" "$root/generator"
cp -r /tmp/explore/out/NZ_style_OLD_ChiselsAndBits /tmp/explore/out/NZ_style_NEW_LittleTiles "$root/worlds/"
cp "$pk/icon_old.png" "$root/worlds/NZ_style_OLD_ChiselsAndBits/icon.png"
cp "$pk/icon_new.png" "$root/worlds/NZ_style_NEW_LittleTiles/icon.png"
for v in wide front detail ceiling grate railing wide_night; do
  cp "/tmp/explore/shots/old_$v.png" "/tmp/explore/shots/new_$v.png" "$root/screenshots/"
done
cp /tmp/explore/shots/sp/sp_old.png "$root/screenshots/old_first_load.png"
cp /tmp/explore/shots/sp/sp_new.png "$root/screenshots/new_first_load.png"
for f in make_worlds.py worldgen.py cnbbuild.py cnb.py nbtrw.py mcworld.py; do cp "/tmp/explore/build/$f" "$root/generator/"; done
cp "$pk/README.md" "$root/README.md"
(cd "$pk" && zip -q -r -X "$zip_out" NZ_style_old_vs_new)
unzip -l "$zip_out" | tail -n +4 | awk '{print $1, $4}'
ls -la "$zip_out"
