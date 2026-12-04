#!/usr/bin/env python3
"""Queue a job for the headless dev client (see tools/dev_client.sh) and wait for it.

    tools/shoot.py --shots frame1 frame4 --out work/shots          # shots from the generated index
    tools/shoot.py --reload --build --shots all                    # after regenerating assets
    tools/shoot.py --quit

The client must already be running with KWT_JOBS pointing at the same jobs directory.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "src/generated/resources/kwt_index.json"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", default=os.environ.get("KWT_JOBS", str(ROOT / "work/jobs")))
    ap.add_argument("--out", default=str(ROOT / "work/shots"))
    ap.add_argument("--shots", nargs="*", default=[], help="shot names from kwt_index.json, or 'all'")
    ap.add_argument("--reload", action="store_true", help="sync generated resources, reload assets and data")
    ap.add_argument("--build", action="store_true", help="run kwt:clear and kwt:build first")
    ap.add_argument("--cmd", action="append", default=[], help="extra server command (repeatable)")
    ap.add_argument("--gamma", type=float, default=None)
    ap.add_argument("--quit", action="store_true")
    ap.add_argument("--no-wait", action="store_true", help="only write the job file")
    ap.add_argument("--timeout", type=float, default=600)
    args = ap.parse_args()

    index = json.loads(INDEX.read_text())
    job = {"out": str(Path(args.out).resolve())}
    if args.reload:
        # Include authored shaders as well as generated models; let Gradle own its output tree.
        subprocess.run([str(ROOT / "gradlew"), "processResources", "--console=plain"], cwd=ROOT, check=True)
        job["reloadResources"] = True
        job["reloadData"] = True
    commands = []
    if args.build:
        commands += ["function kwt:clear", "function kwt:build"]
    commands += args.cmd
    if commands:
        job["commands"] = commands
    names = [s["name"] for s in index["shots"]] if args.shots == ["all"] else args.shots
    shots = []
    for name in names:
        shot = next((s for s in index["shots"] if s["name"] == name), None)
        if shot is None:
            sys.exit(f"unknown shot {name}")
        shot = dict(shot)
        if args.gamma is not None:
            shot["gamma"] = args.gamma
        # Ordinary captures exercise the player-facing command and its camera packet.
        shots.append(shot if args.gamma is not None or args.reload else name)
    if shots:
        job["shots"] = shots
    if args.quit:
        job["quit"] = True

    jobs = Path(args.jobs)
    jobs.mkdir(parents=True, exist_ok=True)
    name = f"{int(time.time() * 1000)}.json"
    tmp = jobs / (name + ".tmp")
    tmp.write_text(json.dumps(job))
    tmp.rename(jobs / name)
    if args.no_wait:
        print(jobs / name)
        return
    done = jobs / (name + ".done")
    deadline = time.time() + args.timeout
    while time.time() < deadline:
        if done.exists():
            print(done.read_text().strip())
            return
        time.sleep(1)
    sys.exit(f"timed out waiting for {done}")


if __name__ == "__main__":
    main()
