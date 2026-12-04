#!/usr/bin/env python3
"""Reference vs render comparison sheets.

    tools/compare.py frame4 [frame3 ...] [--shots work/shots] [--out work/cmp] [--gamma 2.2]

For each shot: reference | render | reference edges (red) drawn over the render. With several shots
a single contact sheet is written as well.
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
REFS = {"frame1": "frame1_bedroom_back.png", "frame2": "frame2_tv_over_shoulder.png",
        "frame3": "frame3_sofa_bucket_closeup.png", "frame4": "frame4_doorway_wide.png"}


def lift(im, gamma):
    if gamma == 1.0:
        return im
    return im.point(lambda v: int(255 * (v / 255) ** (1 / gamma)))


def edges(im):
    g = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(1.2)), dtype=float)
    gx = np.abs(np.diff(g, axis=1, prepend=g[:, :1]))
    gy = np.abs(np.diff(g, axis=0, prepend=g[:1]))
    e = np.hypot(gx, gy)
    return e > max(6.0, np.percentile(e, 93))


def sheet(name, shots, gamma, render_gamma, mode):
    ref = Image.open(ROOT / "reference" / REFS[name]).convert("RGB")
    ren = Image.open(Path(shots) / f"{name}.png").convert("RGB")
    if ren.size != ref.size:
        ren = ren.resize(ref.size, Image.LANCZOS)
    ref_l, ren_l = lift(ref, gamma), lift(ren, render_gamma)
    over = np.asarray(ren_l).copy()
    over[edges(ref_l)] = (255, 40, 40)
    over = Image.fromarray(over)
    panels = {"all": [ref_l, ren_l, over], "pair": [ref_l, ren_l], "over": [over], "render": [ren_l]}[mode]
    out = Image.new("RGB", (sum(p.width for p in panels), ref.height))
    x = 0
    for p in panels:
        out.paste(p, (x, 0))
        x += p.width
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="+")
    ap.add_argument("--shots", default=str(ROOT / "work/shots"))
    ap.add_argument("--out", default=str(ROOT / "work/cmp"))
    ap.add_argument("--gamma", type=float, default=2.2, help="brightening applied to the reference")
    ap.add_argument("--render-gamma", type=float, default=1.0)
    ap.add_argument("--mode", default="all", choices=["all", "pair", "over", "render"])
    ap.add_argument("--scale", type=float, default=1.0)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    sheets = []
    for name in args.names:
        s = sheet(name, args.shots, args.gamma, args.render_gamma, args.mode)
        if args.scale != 1.0:
            s = s.resize((int(s.width * args.scale), int(s.height * args.scale)), Image.LANCZOS)
        s.save(out / f"{name}.png")
        sheets.append(s)
        print(out / f"{name}.png", s.size)
    if len(sheets) > 1:
        w = max(s.width for s in sheets)
        contact = Image.new("RGB", (w, sum(s.height for s in sheets)))
        y = 0
        for s in sheets:
            contact.paste(s, (0, y))
            y += s.height
        contact.save(out / "contact.png")
        print(out / "contact.png", contact.size)


if __name__ == "__main__":
    main()
