"""Tiny world writer for Minecraft 1.12.2 (Forge) saves.

A world is generated *for a specific modpack*: block ids come from the FML registry snapshot of one of the
pack's own saves (the template), and that snapshot is copied into the new level.dat so ids stay valid.
Lighting is computed here with the same rules the game uses (opacity and emission per block are supplied
by the caller, taken from what the pack's real saves show).
"""
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nbtrw
from nbtrw import Byte, ByteArray, Double, Float, Int, IntArray, List, Long

NEIGH = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))


class Pack:
    """Registry + light rules of the pack a world is built for."""

    def __init__(self, template_world, opacity, emission):
        self.template = template_world
        self.level = nbtrw.load_gz(os.path.join(template_world, 'level.dat'))[1]
        self.name2id = {e['K']: int(e['V']) for e in self.level['FML']['Registries']['minecraft:blocks']['ids']}
        self.opacity = opacity      # f(name, meta) -> 0..255
        self.emission = emission    # f(name, meta) -> 0..15
        self._forge_dv = None

    def bid(self, name):
        try:
            return self.name2id[name]
        except KeyError:
            raise KeyError('block %r is not in the pack registry' % name)

    def state(self, name, meta=0):
        """Numeric block state id as used by Chisels & Bits (id | meta << 12)."""
        return self.bid(name) | (meta << 12)

    def check_ref(self, ref):
        """Validate a LittleTiles block reference 'mod:name[:meta]'."""
        parts = ref.split(':')
        self.bid(':'.join(parts[:2]))
        if len(parts) > 2:
            int(parts[2])
        return ref

    def chunk_forge_dv(self):
        """ForgeDataVersion compound of a real chunk of the template (copied verbatim into new chunks)."""
        if self._forge_dv is None:
            rdir = os.path.join(self.template, 'region')
            for f in sorted(os.listdir(rdir)):
                chunks = nbtrw.read_region(os.path.join(rdir, f))
                for root in chunks.values():
                    if 'ForgeDataVersion' in root:
                        self._forge_dv = root['ForgeDataVersion']
                        return self._forge_dv
            self._forge_dv = {}
        return self._forge_dv


class WorldBuilder:
    def __init__(self, pack, biome=127):
        self.pack = pack
        self.biome = biome
        self.blocks = {}   # (x, y, z) -> (name, meta)
        self.tes = {}      # (x, y, z) -> compound without x/y/z

    # ------------------------------------------------------------ editing
    def set(self, x, y, z, name, meta=0, te=None):
        self.pack.bid(name)
        self.blocks[(x, y, z)] = (name, meta)
        if te is not None:
            self.tes[(x, y, z)] = te
        else:
            self.tes.pop((x, y, z), None)

    def fill(self, x0, y0, z0, x1, y1, z1, name, meta=0):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.set(x, y, z, name, meta)

    def clear(self, x, y, z):
        self.blocks.pop((x, y, z), None)
        self.tes.pop((x, y, z), None)

    def get(self, x, y, z):
        return self.blocks.get((x, y, z))

    # ------------------------------------------------------------ lighting
    def compute_light(self, margin=16):
        xs = [p[0] for p in self.blocks]
        zs = [p[2] for p in self.blocks]
        ys = [p[1] for p in self.blocks]
        cx0, cx1 = (min(xs) - margin) >> 4, (max(xs) + margin) >> 4
        cz0, cz1 = (min(zs) - margin) >> 4, (max(zs) + margin) >> 4
        sy0, sy1 = min(ys) >> 4, max(ys) >> 4
        X0, X1 = cx0 * 16, cx1 * 16 + 16
        Z0, Z1 = cz0 * 16, cz1 * 16 + 16
        Y0, Y1 = sy0 * 16, sy1 * 16 + 16
        op = {}
        em = {}
        for pos, (name, meta) in self.blocks.items():
            o = self.pack.opacity(name, meta)
            if o:
                op[pos] = o
            e = self.pack.emission(name, meta)
            if e:
                em[pos] = e
        hm = {}
        for (x, y, z), o in op.items():
            if y + 1 > hm.get((x, z), 0):
                hm[(x, z)] = y + 1

        def inside(p):
            return X0 <= p[0] < X1 and Y0 <= p[1] < Y1 and Z0 <= p[2] < Z1

        def spread(light, sky):
            buckets = [[] for _ in range(16)]
            for p, v in light.items():
                buckets[v].append(p)
            for level in range(15, 1, -1):
                for p in buckets[level]:
                    if light.get(p) != level:
                        continue
                    for d in NEIGH:
                        n = (p[0] + d[0], p[1] + d[1], p[2] + d[2])
                        if not inside(n):
                            continue
                        if sky and n[1] >= hm.get((n[0], n[2]), 0):
                            continue
                        o = op.get(n, 0)
                        if o >= 15:
                            continue
                        v = level - max(1, o)
                        if v > light.get(n, 0):
                            light[n] = v
                            buckets[v].append(n)
            return light

        sky = {}
        for x in range(X0, X1):
            for z in range(Z0, Z1):
                for y in range(max(hm.get((x, z), 0), Y0), Y1):
                    sky[(x, y, z)] = 15
        sky = spread(sky, True)
        blk = spread(dict(em), False)
        self.light = {'sky': sky, 'block': blk, 'hm': hm, 'chunks': (cx0, cx1, cz0, cz1), 'sections': (sy0, sy1)}
        return self.light

    # ------------------------------------------------------------ writing
    def _chunk(self, cx, cz):
        lt = self.light
        sy0, sy1 = lt['sections']
        sections = List([], 10)
        tes = List([], 10)
        for sy in range(sy0, sy1 + 1):
            blocks = bytearray(4096)
            add = bytearray(2048)
            data = bytearray(2048)
            bl = bytearray(2048)
            sl = bytearray(2048)
            any_block = any_light = need_add = False
            for ly in range(16):
                y = sy * 16 + ly
                for lz in range(16):
                    z = cz * 16 + lz
                    for lx in range(16):
                        x = cx * 16 + lx
                        i = (ly << 8) | (lz << 4) | lx
                        b = self.blocks.get((x, y, z))
                        if b:
                            bid = self.pack.bid(b[0])
                            blocks[i] = bid & 255
                            if bid > 255:
                                nbtrw.nib_set(add, i, bid >> 8)
                                need_add = True
                            if b[1]:
                                nbtrw.nib_set(data, i, b[1])
                            any_block = True
                        v = lt['block'].get((x, y, z), 0)
                        if v:
                            nbtrw.nib_set(bl, i, v)
                            any_light = True
                        s = lt['sky'].get((x, y, z), 0)
                        if s:
                            nbtrw.nib_set(sl, i, s)
                        if s != 15:
                            any_light = True
            if not (any_block or any_light):
                continue
            sec = {'Y': Byte(sy), 'Blocks': ByteArray(bytes(blocks))}
            if need_add:
                sec['Add'] = ByteArray(bytes(add))
            sec['Data'] = ByteArray(bytes(data))
            sec['BlockLight'] = ByteArray(bytes(bl))
            sec['SkyLight'] = ByteArray(bytes(sl))
            sections.append(sec)
        for (x, y, z), te in sorted(self.tes.items()):
            if x >> 4 == cx and z >> 4 == cz:
                full = {'x': Int(x), 'y': Int(y), 'z': Int(z)}
                full.update(te)
                tes.append(full)
        hm = [lt['hm'].get((cx * 16 + (i & 15), cz * 16 + (i >> 4)), 0) for i in range(256)]
        level = {
            'xPos': Int(cx), 'zPos': Int(cz),
            'LastUpdate': Long(0), 'InhabitedTime': Long(0),
            'TerrainPopulated': Byte(1), 'LightPopulated': Byte(1),
            'Biomes': ByteArray(bytes([self.biome]) * 256),
            'HeightMap': IntArray(hm),
            'Sections': sections,
            'Entities': List([], 0),
            'TileEntities': tes if len(tes) else List([], 0),
        }
        root = {'Level': level, 'DataVersion': Int(1343)}
        fdv = self.pack.chunk_forge_dv()
        if fdv:
            root['ForgeDataVersion'] = fdv
        return root

    def write(self, out_dir, level_name, spawn, player_pos, player_rot, generator_options='3;minecraft:air;127', empty_margin=2):
        if os.path.exists(out_dir):
            shutil.rmtree(out_dir)
        os.makedirs(os.path.join(out_dir, 'region'))
        self.compute_light()
        cx0, cx1, cz0, cz1 = self.light['chunks']
        cx0 -= empty_margin
        cz0 -= empty_margin
        cx1 += empty_margin
        cz1 += empty_margin
        regions = {}
        for cx in range(cx0, cx1 + 1):
            for cz in range(cz0, cz1 + 1):
                regions.setdefault((cx >> 5, cz >> 5), {})[(cx & 31, cz & 31)] = self._chunk(cx, cz)
        for (rx, rz), chunks in regions.items():
            nbtrw.write_region(os.path.join(out_dir, 'region', 'r.%d.%d.mca' % (rx, rz)), chunks, timestamp=0)
        self._write_level(out_dir, level_name, spawn, player_pos, player_rot, generator_options)
        return {'chunks': (cx1 - cx0 + 1) * (cz1 - cz0 + 1), 'regions': len(regions)}

    def _write_level(self, out_dir, level_name, spawn, player_pos, player_rot, generator_options):
        src = self.pack.level
        root = {}
        # keep the registry snapshot and Forge sections exactly as the pack wrote them
        for k in src:
            if k != 'Data':
                root[k] = src[k]
        d = dict(src['Data'])
        d['LevelName'] = level_name
        d['SpawnX'], d['SpawnY'], d['SpawnZ'] = Int(spawn[0]), Int(spawn[1]), Int(spawn[2])
        d['Time'] = Long(6000)
        d['DayTime'] = Long(6000)
        d['LastPlayed'] = Long(int(time.time() * 1000))
        d['GameType'] = Int(1)
        d['Difficulty'] = Byte(0)
        d['hardcore'] = Byte(0)
        d['allowCommands'] = Byte(1)
        d['MapFeatures'] = Byte(0)
        d['raining'] = Byte(0)
        d['thundering'] = Byte(0)
        d['rainTime'] = Int(10 ** 8)
        d['thunderTime'] = Int(10 ** 8)
        d['clearWeatherTime'] = Int(10 ** 8)
        d['generatorName'] = 'flat'
        d['generatorOptions'] = generator_options
        d['SizeOnDisk'] = Long(0)
        d['DimensionData'] = {}
        rules = dict(d.get('GameRules', {}))
        rules.update({'doDaylightCycle': 'false', 'doWeatherCycle': 'false', 'doMobSpawning': 'false',
                      'sendCommandFeedback': 'false', 'commandBlockOutput': 'false', 'spawnRadius': '0',
                      'keepInventory': 'true', 'doFireTick': 'false', 'mobGriefing': 'false', 'randomTickSpeed': '0',
                      'announceAdvancements': 'false'})
        d['GameRules'] = rules
        p = dict(d.get('Player', {}))
        # never carry the original author's personal state into a new world
        for k in ('ForgeCaps', 'ForgeData', 'UUIDMost', 'UUIDLeast', 'ActiveEffects', 'Spawns', 'SpawnX', 'SpawnY', 'SpawnZ',
                  'SpawnForced', 'recipeBook', 'Tags'):
            p.pop(k, None)
        p['Inventory'] = List([], 0)
        p['EnderItems'] = List([], 0)
        p['Pos'] = List([Double(player_pos[0]), Double(player_pos[1]), Double(player_pos[2])], 6)
        p['Motion'] = List([Double(0), Double(0), Double(0)], 6)
        p['Rotation'] = List([Float(player_rot[0]), Float(player_rot[1])], 5)
        p['Dimension'] = Int(0)
        p['playerGameType'] = Int(1)
        p['OnGround'] = Byte(0)
        p['FallDistance'] = Float(0)
        p['Health'] = Float(20)
        p['Fire'] = nbtrw.Short(-20)
        p['HurtTime'] = nbtrw.Short(0)
        p['DeathTime'] = nbtrw.Short(0)
        p['XpLevel'] = Int(0)
        p['XpTotal'] = Int(0)
        p['XpP'] = Float(0)
        p['Score'] = Int(0)
        p['SelectedItemSlot'] = Int(0)
        p['abilities'] = {'invulnerable': Byte(1), 'mayfly': Byte(1), 'instabuild': Byte(1), 'mayBuild': Byte(1),
                          'flying': Byte(1), 'walkSpeed': Float(0.1), 'flySpeed': Float(0.05)}
        d['Player'] = p
        root['Data'] = d
        nbtrw.save_gz(os.path.join(out_dir, 'level.dat'), root)


# ---------------------------------------------------------------- tile entity helpers

def lt_te(pack, tiles, grid=16):
    """LittleTiles tile entity. tiles: [(block_ref, [box, ...])], box = (x0, y0, z0, x1, y1, z1) in grid units."""
    tl = List([], 10)
    for ref, boxes in tiles:
        pack.check_ref(ref)
        for b in boxes:
            if not (len(b) == 6 and all(0 <= v <= grid for v in b) and b[0] < b[3] and b[1] < b[4] and b[2] < b[5]):
                raise ValueError('bad box %r for grid %d' % (b, grid))
        if len(boxes) == 1:
            tl.append({'box': IntArray(boxes[0]), 'block': ref})
        else:
            tl.append({'boxes': List([IntArray(b) for b in boxes], 11), 'block': ref})
    te = {'id': 'minecraft:littletilestileentity'}
    if grid != 16:
        te['grid'] = Int(grid)
    te['content'] = {'tiles': tl, 'children': List([], 0)}
    return te


def lt_check_overlap(tiles, grid):
    """Raise if any two boxes of a block intersect (LittleTiles never produces overlapping tiles)."""
    cells = set()
    for _ref, boxes in tiles:
        for b in boxes:
            for x in range(b[0], b[3]):
                for y in range(b[1], b[4]):
                    for z in range(b[2], b[5]):
                        if (x, y, z) in cells:
                            raise ValueError('overlapping LittleTiles boxes at %r (grid %d)' % ((x, y, z), grid))
                        cells.add((x, y, z))
    return len(cells), grid ** 3
