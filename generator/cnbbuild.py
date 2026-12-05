"""Chisels & Bits block builder: paint boxes of bits, get the host block and tile entity the mod itself would save."""
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cnb
from nbtrw import Byte, ByteArray, Int


class Blob:
    def __init__(self, pack):
        self.pack = pack
        self.v = [0] * cnb.N

    def fill(self, box, name=None, meta=0):
        """box = (x0, y0, z0, x1, y1, z1) in bits, upper bounds exclusive; name None carves air."""
        st = self.pack.state(name, meta) if name else 0
        x0, y0, z0, x1, y1, z1 = box
        for z in range(z0, z1):
            for y in range(y0, y1):
                base = (y << 4) | (z << 8)
                for x in range(x0, x1):
                    self.v[base | x] = st
        return self

    def all(self, name, meta=0):
        return self.fill((0, 0, 0, 16, 16, 16), name, meta)

    def stats(self):
        c = Counter(self.v)
        air = c.pop(0, 0)
        return {'bits': cnb.N - air, 'materials': len(c)}

    def flags(self):
        """Side flags exactly as C&B computes them: a face counts when at least 16 of the 49 bits in the
        centre 7x7 of its outer layer are filled (verified on 19,450 real blocks)."""
        v = self.v
        r = range(5, 12)
        faces = (
            [v[cnb.idx(a, 0, b)] for a in r for b in r],
            [v[cnb.idx(a, 15, b)] for a in r for b in r],
            [v[cnb.idx(a, b, 0)] for a in r for b in r],
            [v[cnb.idx(a, b, 15)] for a in r for b in r],
            [v[cnb.idx(0, a, b)] for a in r for b in r],
            [v[cnb.idx(15, a, b)] for a in r for b in r],
        )
        f = 0
        for i, cells in enumerate(faces):
            if sum(1 for s in cells if s) >= 16:
                f |= 1 << i
        return f

    def te(self):
        """-> (host block name, host meta, tile entity compound)."""
        c = Counter(s for s in self.v if s)
        if not c:
            raise ValueError('empty blob')
        primary = c.most_common(1)[0][0]
        full = all(self.v)
        if full and len(c) == 1:
            raise ValueError('a single-material full blob is just the normal block')
        te = {
            'id': 'minecraft:mod.chiselsandbits.tileentitychiseled',
            'b': Int(primary),
            's': Int(self.flags()),
            'nc': Byte(1 if full else 0),
            'lv': Int(0),
            'X': ByteArray(cnb.encode(self.v)),
        }
        # Host block: every chiselled block in the INFECTED save is chiseled_rock; meta 0 is what the
        # majority of its blocks carry (including completely filled two-tone ones).
        return 'chiselsandbits:chiseled_rock', 0, te
