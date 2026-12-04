#!/usr/bin/env python3
"""Vanishing-point analysis of a reference frame (camera rotation and focal length estimate).

    tools/vp.py reference/frame4_doorway_wide.png [--out work/vp4.png]

Detects line segments, finds the dominant vanishing points with RANSAC and prints them together
with the focal lengths implied by each orthogonal pair. The overlay colours segments by VP.
"""
import argparse
import math
import random

import cv2
import numpy as np


def seg_line(s):
    p1 = np.array([s[0], s[1], 1.0])
    p2 = np.array([s[2], s[3], 1.0])
    return np.cross(p1, p2)


def angle_to_vp(s, vp):
    """Angle between a segment and the direction from its midpoint to the vanishing point."""
    mx, my = (s[0] + s[2]) / 2, (s[1] + s[3]) / 2
    dx, dy = s[2] - s[0], s[3] - s[1]
    if abs(vp[2]) < 1e-9:
        vx, vy = vp[0], vp[1]
    else:
        vx, vy = vp[0] / vp[2] - mx, vp[1] / vp[2] - my
    c = abs(dx * vx + dy * vy) / (math.hypot(dx, dy) * math.hypot(vx, vy) + 1e-12)
    return math.degrees(math.acos(min(1.0, c)))


def refine(segs, vp_init, tol):
    inl = [s for s in segs if angle_to_vp(s, vp_init) < tol]
    if len(inl) < 2:
        return vp_init, inl
    lines = np.array([seg_line(s) / np.linalg.norm(seg_line(s)[:2]) for s in inl])
    w = np.array([math.hypot(s[2] - s[0], s[3] - s[1]) for s in inl])
    _, _, vt = np.linalg.svd(lines * w[:, None])
    return vt[-1], inl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--out", default="work/vp.png")
    ap.add_argument("--minlen", type=float, default=28)
    ap.add_argument("--tol", type=float, default=1.6)
    ap.add_argument("--n", type=int, default=4)
    ap.add_argument("--gamma", type=float, default=2.2)
    ap.add_argument("--roi", nargs=4, type=int, default=None, help="x1 y1 x2 y2: only use segments inside")
    args = ap.parse_args()
    random.seed(1)

    bgr = cv2.imread(args.image)
    h, w = bgr.shape[:2]
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    gray = (255 * gray ** (1 / args.gamma)).astype(np.uint8)
    lsd = cv2.createLineSegmentDetector(cv2.LSD_REFINE_STD)
    segs = lsd.detect(gray)[0].reshape(-1, 4)
    segs = [s for s in segs if math.hypot(s[2] - s[0], s[3] - s[1]) >= args.minlen]
    if args.roi:
        x1, y1, x2, y2 = args.roi
        segs = [s for s in segs if x1 <= (s[0] + s[2]) / 2 <= x2 and y1 <= (s[1] + s[3]) / 2 <= y2]
    print(f"{w}x{h}, {len(segs)} segments")

    remaining = list(segs)
    colours = [(0, 0, 255), (0, 255, 0), (255, 128, 0), (255, 0, 255), (0, 255, 255)]
    vis = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    vps = []
    for k in range(args.n):
        if len(remaining) < 6:
            break
        best, best_score = None, 0
        for _ in range(3000):
            a, b = random.sample(remaining, 2)
            vp = np.cross(seg_line(a), seg_line(b))
            if np.linalg.norm(vp) < 1e-9:
                continue
            score = sum(math.hypot(s[2] - s[0], s[3] - s[1]) for s in remaining if angle_to_vp(s, vp) < args.tol)
            if score > best_score:
                best, best_score = vp, score
        vp, inl = refine(remaining, best, args.tol)
        vp, inl = refine(remaining, vp, args.tol)
        vps.append(vp)
        if abs(vp[2]) > 1e-9:
            desc = f"({vp[0] / vp[2]:.0f}, {vp[1] / vp[2]:.0f})"
        else:
            desc = "at infinity"
        print(f"VP{k}: {desc}  inliers={len(inl)} length={best_score:.0f}")
        for s in inl:
            cv2.line(vis, (int(s[0]), int(s[1])), (int(s[2]), int(s[3])), colours[k % len(colours)], 2)
        ids = {id(s) for s in inl}
        remaining = [s for s in remaining if id(s) not in ids]

    cx, cy = w / 2, h / 2
    pts = [(v[0] / v[2] - cx, v[1] / v[2] - cy) if abs(v[2]) > 1e-9 else None for v in vps]
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            if pts[i] is None or pts[j] is None:
                continue
            d = -(pts[i][0] * pts[j][0] + pts[i][1] * pts[j][1])
            if d > 0:
                f = math.sqrt(d)
                print(f"VP{i} x VP{j}: f = {f:.0f} px, vfov = {2 * math.degrees(math.atan(h / 2 / f)):.1f} deg, "
                      f"hfov = {2 * math.degrees(math.atan(w / 2 / f)):.1f} deg")
    cv2.imwrite(args.out, vis)
    print(args.out)


if __name__ == "__main__":
    main()
