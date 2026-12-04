#!/usr/bin/env bash
# Starts the Fabric dev client headless (Xvfb + Mesa llvmpipe) with the shot service enabled.
# The client creates a fresh flat world and then executes the *.json jobs found in $KWT_JOBS
# (default: work/jobs). Use tools/shoot.py to queue jobs and wait for them.
set -euo pipefail
cd "$(dirname "$0")/.."
export KWT_JOBS="${KWT_JOBS:-$PWD/work/jobs}"
mkdir -p run "$KWT_JOBS"
cp tools/dev_options.txt run/options.txt
export LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=llvmpipe
exec xvfb-run -a -s "-screen 0 1920x1200x24" ./gradlew runClient --console=plain "$@"
