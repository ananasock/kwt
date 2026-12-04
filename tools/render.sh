#!/usr/bin/env bash
# One-shot render: regenerate the scene, start the headless dev client, build the scene in a
# fresh flat world, write the requested shots to work/shots and quit. Takes about a minute.
#
#   tools/render.sh all            # every shot in kwt_index.json
#   tools/render.sh frame3 frame4
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tools/build_scene.py
rm -rf work/jobs
mkdir -p work/jobs work/shots
python3 tools/shoot.py --no-wait --build --quit --shots "$@" >/dev/null
timeout 420 tools/dev_client.sh >work/client.log 2>&1 || echo "client exited with $?"
grep -E "\[kwt\] (shot|job finished)|Failed to load function|Couldn't load|Unknown block|Missing model|Unable to load model|Exception loading" work/client.log | cut -c1-220 | tail -25 || true
