#!/usr/bin/env python3
"""Fit a shot camera to landmarks: scene points (px) paired with reference-frame pixels.

    tools/fitcam.py frame3 [--fix f] [--fix pitch] ...

Landmarks live in tools/kwtgen/landmarks.py. Prints the fitted scene-space camera (the values to
put into layout.cameras) and per-landmark residuals.
"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from kwtgen.camera import Camera  # noqa: E402
from kwtgen.landmarks import LANDMARKS  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("shot")
    ap.add_argument("--fix", action="append", default=[], choices=["x", "y", "z", "yaw", "pitch", "f"])
    args = ap.parse_args()
    spec = LANDMARKS[args.shot]
    size = spec["size"]
    names = ["x", "y", "z", "yaw", "pitch", "f"]
    start = dict(zip(names, list(spec["start"])))
    free = [n for n in names if n not in args.fix]

    def cam(v):
        p = dict(start)
        p.update(dict(zip(free, v)))
        return Camera((p["x"], p["y"], p["z"]), p["yaw"], p["pitch"], f=p["f"], size=size, roll=spec.get("roll", 0))

    def resid(v):
        c = cam(v)
        out = []
        for _, pt, px, *w in spec["points"]:
            u, vv, depth = c.project(pt)
            wt = w[0] if w else 1.0
            # px entries may leave a coordinate unknown (None): only the known one constrains.
            if px[0] is not None:
                out.append(wt * (u - px[0]))
            if px[1] is not None:
                out.append(wt * (vv - px[1]))
        return out

    sol = least_squares(resid, [start[n] for n in free], x_scale=[1 if n in "xyz" else (0.5 if n != "f" else 20)
                                                               for n in free])
    c = cam(sol.x)
    print(f"pos ({c.pos[0]:.2f}, {c.pos[1]:.2f}, {c.pos[2]:.2f})  yaw {c.yaw:.2f}  pitch {c.pitch:.2f}  "
          f"f {c.f:.1f}  (vfov {c.fov:.2f})")
    err = []
    for name, pt, px, *w in spec["points"]:
        u, v, _ = c.project(pt)
        du = None if px[0] is None else u - px[0]
        dv = None if px[1] is None else v - px[1]
        err += [d for d in (du, dv) if d is not None]
        fmt = lambda d: "   -  " if d is None else f"{d:6.1f}"
        print(f"  {name:28s} -> ({u:7.1f},{v:7.1f})  err ({fmt(du)},{fmt(dv)})")
    print(f"rms {math.sqrt(np.mean(np.square(err))):.1f} px")


if __name__ == "__main__":
    main()
