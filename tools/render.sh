#!/usr/bin/env bash
# One-shot render: regenerate the scene, start the headless dev client, build the scene in a
# fresh flat world, write the requested shots to work/shots and quit. Takes about a minute.
#
#   tools/render.sh all            # every shot in kwt_index.json
#   tools/render.sh frame3 frame4
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tools/build_scene.py
mkdir -p work/jobs work/shots
export KWT_JOBS="$(mktemp -d "$PWD/work/jobs/render.XXXXXX")"
job=$(python3 tools/shoot.py --no-wait --build --quit --shots "${@:-all}")
status=0
timeout 420 tools/dev_client.sh >work/client.log 2>&1 || status=$?
grep -E "\[kwt\] (shot|job finished)|Failed to load function|Couldn't load|Unknown block|Missing model|Unable to load model|Exception loading" work/client.log | cut -c1-220 | tail -25 || true
if (( status != 0 )) || ! grep -qx ok "$job.done"; then
    tail -25 work/client.log >&2
    exit 1
fi
