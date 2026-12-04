#!/usr/bin/env python3
"""Crop/zoom helper for studying the reference frames and comparing renders.

    tools/crop.py REF.png x1 y1 x2 y2 [scale] [-o out.png] [--grid N] [--gain G]

--grid draws labelled grid lines every N source pixels, --gain brightens dark frames.
"""
import argparse
from PIL import Image, ImageDraw, ImageEnhance


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("box", nargs=4, type=int)
    ap.add_argument("scale", nargs="?", type=float, default=2.0)
    ap.add_argument("-o", "--out", default="work/crop.png")
    ap.add_argument("--grid", type=int, default=0)
    ap.add_argument("--gain", type=float, default=1.0)
    ap.add_argument("--gamma", type=float, default=1.0)
    args = ap.parse_args()

    im = Image.open(args.image).convert("RGB")
    x1, y1, x2, y2 = args.box
    im = im.crop((x1, y1, x2, y2))
    if args.gamma != 1.0:
        im = im.point(lambda v: int(255 * (v / 255) ** (1 / args.gamma)))
    if args.gain != 1.0:
        im = ImageEnhance.Brightness(im).enhance(args.gain)
    s = args.scale
    im = im.resize((int(im.width * s), int(im.height * s)), Image.NEAREST if s >= 3 else Image.LANCZOS)
    if args.grid:
        d = ImageDraw.Draw(im)
        gx = (x1 // args.grid + 1) * args.grid
        while gx < x2:
            px = (gx - x1) * s
            d.line([(px, 0), (px, im.height)], fill=(255, 255, 0), width=1)
            d.text((px + 2, 2), str(gx), fill=(255, 255, 0))
            gx += args.grid
        gy = (y1 // args.grid + 1) * args.grid
        while gy < y2:
            py = (gy - y1) * s
            d.line([(0, py), (im.width, py)], fill=(0, 255, 255), width=1)
            d.text((2, py + 2), str(gy), fill=(0, 255, 255))
            gy += args.grid
    im.save(args.out)
    print(args.out, im.size)


if __name__ == "__main__":
    main()
