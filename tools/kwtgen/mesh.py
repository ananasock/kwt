"""Blockbuster-format props (model.obj + skins/default.png, one OBJ unit = one block) as mesh models.

Unlike box props these keep their triangles: the mod bakes them straight into quads (see
client/MeshModel.java). Mesh px follow block-model space, so the OBJ origin sits at (8, 0, 8).
"""
from pathlib import Path

import numpy as np
from PIL import Image


class Mesh:
    def __init__(self, src_dir, name=None, label=None, sound="metal"):
        src = Path(src_dir)
        self.name = name or src.name
        self.label = label or self.name.replace("_", " ").title()
        self.sound = sound
        self.skin = Image.open(src / "skins/default.png").convert("RGBA")
        v, vt, self.faces = [], [], []
        for line in (src / "model.obj").read_text().splitlines():
            parts = line.split()
            if not parts:
                continue
            if parts[0] == "v":
                v.append([float(c) for c in parts[1:4]])
            elif parts[0] == "vt":
                vt.append([float(parts[1]), 1.0 - float(parts[2])])  # OBJ v runs bottom-up
            elif parts[0] == "f":
                idx = [tuple(int(i) - 1 for i in p.split("/")[:2]) for p in parts[1:]]
                for i in range(1, len(idx) - 1, 2):  # fan of quads, last one a triangle if odd
                    self.faces.append([idx[0], idx[i], idx[i + 1], idx[min(i + 2, len(idx) - 1)]])
        self.verts = np.array(v) * 16.0 + (8.0, 0.0, 8.0)
        self.uvs = np.array(vt)

    def bounds(self):
        return self.verts.min(axis=0), self.verts.max(axis=0)

    def quads(self):
        """[x, y, z, u, v] * 4 per face, positions in blocks, uv as fractions of the skin."""
        return [[round(float(c), 5) for vi, ti in face for c in (*self.verts[vi] / 16.0, *self.uvs[ti])]
                for face in self.faces]

    def side_report(self):
        """Mean skin colour and extent of the faces looking along each axis (to find screen/back)."""
        px = np.asarray(self.skin)[:, :, :3].astype(float)
        h, w = px.shape[:2]
        out = {}
        for face in self.faces:
            p = self.verts[[vi for vi, _ in face]]
            n = np.cross(p[1] - p[0], p[2] - p[0])
            if np.linalg.norm(n) < 1e-9:
                continue
            n /= np.linalg.norm(n)
            ax = int(np.argmax(np.abs(n)))
            if abs(n[ax]) < 0.99:
                continue
            key = "xyz"[ax] + ("+" if n[ax] > 0 else "-")
            uv = self.uvs[[ti for _, ti in face]]
            out.setdefault(key, []).append((p.min(0), p.max(0), uv.min(0), uv.max(0)))
        for key, items in sorted(out.items()):
            lo, hi = np.min([i[0] for i in items], 0), np.max([i[1] for i in items], 0)
            u0, u1 = np.min([i[2] for i in items], 0), np.max([i[3] for i in items], 0)
            x0, y0, x1, y1 = int(u0[0] * w), int(u0[1] * h), int(np.ceil(u1[0] * w)), int(np.ceil(u1[1] * h))
            mean = px[y0:max(y1, y0 + 1), x0:max(x1, x0 + 1)].mean(axis=(0, 1)).round(1)
            print(f"{self.name} {key}: faces={len(items)} px={lo.round(2)}..{hi.round(2)} skin=({x0},{y0})-({x1},{y1}) mean={mean}")


if __name__ == "__main__":
    import sys
    for d in sys.argv[1:]:
        Mesh(d).side_report()
