"""Random-access view of a 1.12.2 world: blocks by name, tile entities by position."""
import os
import sys

sys.path.insert(0, '/tmp/explore/build')
import nbtrw


class World:
    def __init__(self, path):
        self.path = path
        self.level = nbtrw.load_gz(os.path.join(path, 'level.dat'))[1]
        self.id2name = {}
        self.name2id = {}
        try:
            for e in self.level['FML']['Registries']['minecraft:blocks']['ids']:
                self.id2name[int(e['V'])] = e['K']
                self.name2id[e['K']] = int(e['V'])
        except KeyError:
            pass
        self._regions = {}
        self._chunks = {}

    def chunk(self, cx, cz):
        key = (cx, cz)
        if key in self._chunks:
            return self._chunks[key]
        rk = (cx >> 5, cz >> 5)
        if rk not in self._regions:
            p = os.path.join(self.path, 'region', 'r.%d.%d.mca' % rk)
            self._regions[rk] = nbtrw.read_region(p) if os.path.exists(p) else {}
        root = self._regions[rk].get((cx & 31, cz & 31))
        ch = None
        if root is not None:
            lv = root['Level']
            secs = {int(s['Y']): s for s in lv.get('Sections', [])}
            tes = {(int(t['x']), int(t['y']), int(t['z'])): t for t in lv.get('TileEntities', [])}
            ch = {'level': lv, 'sections': secs, 'tes': tes}
        self._chunks[key] = ch
        return ch

    def block(self, x, y, z):
        """-> (numeric id, meta); (0, 0) for missing chunks/sections."""
        ch = self.chunk(x >> 4, z >> 4)
        if ch is None or y < 0 or y > 255:
            return 0, 0
        s = ch['sections'].get(y >> 4)
        if s is None:
            return 0, 0
        i = ((y & 15) << 8) | ((z & 15) << 4) | (x & 15)
        bid = s['Blocks'][i]
        add = s.get('Add')
        if add:
            bid |= nbtrw.nib_get(add, i) << 8
        return bid, nbtrw.nib_get(s['Data'], i)

    def light(self, x, y, z):
        ch = self.chunk(x >> 4, z >> 4)
        if ch is None:
            return None
        s = ch['sections'].get(y >> 4)
        if s is None:
            return None
        i = ((y & 15) << 8) | ((z & 15) << 4) | (x & 15)
        return nbtrw.nib_get(s['BlockLight'], i), nbtrw.nib_get(s['SkyLight'], i)

    def name(self, x, y, z):
        bid, meta = self.block(x, y, z)
        return self.id2name.get(bid, 'id%d' % bid), meta

    def te(self, x, y, z):
        ch = self.chunk(x >> 4, z >> 4)
        return None if ch is None else ch['tes'].get((x, y, z))

    def all_chunks(self):
        rdir = os.path.join(self.path, 'region')
        for f in sorted(os.listdir(rdir)):
            if not f.endswith('.mca'):
                continue
            _, rx, rz, _ = f.split('.')
            rx, rz = int(rx), int(rz)
            if (rx, rz) not in self._regions:
                self._regions[(rx, rz)] = nbtrw.read_region(os.path.join(rdir, f))
            for (lx, lz) in sorted(self._regions[(rx, rz)]):
                yield rx * 32 + lx, rz * 32 + lz, self.chunk(rx * 32 + lx, rz * 32 + lz)


WORLDS = {
    'infected': '/tmp/explore/infected/INFECTED_v1.1 (DISCORD)/КАРТА/INFCTD',
    'winter': '/tmp/explore/winter/.minecraft/saves/WINTER DebtHunt v0.5',
    'knock': '/tmp/explore/knock/.minecraft/saves/HW25',
    'ghost': '/tmp/explore/ghost/GhostREMONT_v0.3.1/.minecraft/saves/trs',
    'lab': '/tmp/explore/lab/LABORATORY_NZ/КАРТА/LABORATORY',
    'blizzard': '/tmp/explore/blizzard/saves/blizzard',
}


def open_world(key):
    return World(WORLDS.get(key, key))
