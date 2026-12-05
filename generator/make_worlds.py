#!/usr/bin/env python3
"""Build the same small service-corridor corner twice:

  old  - the 2021-2024 way (INFECTED pack): shell of the team's own textured blocks, detail carved with
         Chisels & Bits as 1-bit inlays, prop blocks from the pack's own mod.
  new  - the 2024-2026 way (GhostREMONT pack): shell of Chisel-mod blocks, detail as LittleTiles boxes,
         prop blocks from the newer mod.

Every shape used here is one that occurs in the team's real saves (counts in comments = how often that
exact shape appears there); only the arrangement is new.

Layout (x east, y up, z south), identical in both worlds:
  floor y=20 (x 0..8, z 0..5), foundation y=19, back wall z=0, left wall x=0, wall rows y=21..24,
  ceiling strip y=25 over z 0..3, door in the back wall at x=5, floor grate at x 5..6 / z 3,
  railing along the open right edge (x=8).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import worldgen
from cnbbuild import Blob
from worldgen import lt_check_overlap, lt_te

FLOOR, Y0, Y1, CEIL = 20, 21, 24, 25
W, D = 8, 5            # x 0..W, z 0..D
DOOR_X = 5
PIT = ((5, 3), (6, 3))
N, S, WEST, E = 2, 3, 4, 5   # facing metas used by the pack's MCreator blocks

SPAWN = (4, 21, 4)
PLAYER_POS = (11.5, 23.6, 10.5)
PLAYER_ROT = (137.0, 12.0)

stats = {}


def count(kind, n=1):
    stats[kind] = stats.get(kind, 0) + n


# =============================================================== OLD: INFECTED / Chisels & Bits
def old_opacity(name, meta):
    # read off the stored light of the real save: the pack's own blocks let light through,
    # chiselled blocks do too unless flagged full (meta 1), water dims by 3
    if name == 'minecraft:water':
        return 3
    if name == 'chiselsandbits:chiseled_rock':
        return 255 if meta == 1 else 0
    if name.startswith('minecraft:') and name not in ('minecraft:barrier',):
        return 255
    return 0


def old_emission(name, meta):
    return 9 if name in ('ifc:lamp1', 'ifc:lamp2', 'ifc:lamp1_nolimit', 'ifc:lamp2_nolimit') else 0


def build_old(template):
    pack = worldgen.Pack(template, old_opacity, old_emission)
    wb = worldgen.WorldBuilder(pack, biome=1)
    WALL, WALL2, BAND, FLOORMAT, EDGE, CEILMAT = 'ifc:plate4', 'ifc:plate2', 'ifc:concrete3', 'ifc:plate3', 'ifc:concrete1', 'ifc:concrete3'

    def cnb_block(x, y, z, blob):
        name, meta, te = blob.te()
        wb.set(x, y, z, name, meta, te)
        s = blob.stats()
        count('detail blocks')
        count('bits placed', s['bits'])

    # --- layer 1: shell of full blocks
    wb.fill(0, FLOOR - 1, 0, W, FLOOR - 1, D, EDGE)
    wb.fill(0, FLOOR, 0, W, FLOOR, D, EDGE)
    wb.fill(1, FLOOR, 1, W, FLOOR, D, FLOORMAT)
    wb.fill(0, Y0, 0, W, Y1, 0, WALL)
    wb.fill(0, Y0, 1, 0, Y1, D, WALL2)
    wb.fill(0, CEIL, 0, W, CEIL, 3, CEILMAT)

    # --- layer 2: Chisels & Bits detail (each block is a 16x16x16 grid of bits)
    for x in range(1, W + 1):
        if x == DOOR_X:
            continue
        # skirting: 4 bits tall, 1 bit deep, let into the room face (x54 in INFECTED)
        b = Blob(pack).all(WALL).fill((0, 0, 15, 16, 4, 16), BAND)
        # cornice: 7 bits of ceiling concrete let into the top of the wall face (x52)
        t = Blob(pack).all(WALL).fill((0, 9, 15, 16, 16, 16), BAND)
        if x == DOOR_X - 1:      # door jamb: 1-bit lining on the side facing the opening
            b.fill((15, 0, 0, 16, 16, 16), BAND)
        if x == DOOR_X + 1:
            b.fill((0, 0, 0, 1, 16, 16), BAND)
        cnb_block(x, Y0, 0, b)
        cnb_block(x, Y1, 0, t)
    cnb_block(DOOR_X - 1, Y0 + 1, 0, Blob(pack).all(WALL).fill((15, 0, 0, 16, 16, 16), BAND))
    cnb_block(DOOR_X + 1, Y0 + 1, 0, Blob(pack).all(WALL).fill((0, 0, 0, 1, 16, 16), BAND))
    cnb_block(DOOR_X, Y0 + 2, 0, Blob(pack).all(WALL).fill((0, 0, 0, 16, 1, 16), BAND))        # lintel lining
    cnb_block(DOOR_X, Y1, 0, Blob(pack).all(WALL).fill((0, 9, 15, 16, 16, 16), BAND))
    # outside corner and left wall: the same bands, full thickness (x27 / x33 with plate2)
    cnb_block(0, Y0, 0, Blob(pack).all(WALL).fill((0, 0, 0, 16, 4, 16), BAND))
    cnb_block(0, Y1, 0, Blob(pack).all(WALL).fill((0, 9, 0, 16, 16, 16), BAND))
    for z in range(1, D + 1):
        cnb_block(0, Y0, z, Blob(pack).all(WALL2).fill((0, 0, 0, 16, 4, 16), BAND))
        cnb_block(0, Y1, z, Blob(pack).all(WALL2).fill((0, 9, 0, 16, 16, 16), BAND))
    # floor grate: a single layer of grate bits flush with the floor (x91)
    for (x, z) in PIT:
        cnb_block(x, FLOOR, z, Blob(pack).fill((0, 15, 0, 16, 16, 16), 'ifc:grid2'))
    # yellow safety railing: 1-bit posts and rail on the outer edge (x18 in this orientation)
    for z in range(1, D + 1):
        r = Blob(pack)
        r.fill((15, 0, 0, 16, 9, 1), 'minecraft:concrete', 4)
        r.fill((15, 0, 15, 16, 9, 16), 'minecraft:concrete', 4)
        r.fill((15, 8, 1, 16, 9, 15), 'minecraft:concrete', 4)
        cnb_block(W, Y0, z, r)

    # --- layer 3: prop blocks from the pack's mod (one block per object, facing in the metadata)
    def prop(x, y, z, name, meta=0):
        wb.set(x, y, z, name, meta)
        count('prop blocks')

    wb.fill(DOOR_X, Y0, -1, DOOR_X, Y0 + 1, -1, 'ifc:concrete5')      # blind stub behind the door
    prop(DOOR_X, Y0, 0, 'ifc:doordown', S)
    prop(DOOR_X, Y0 + 1, 0, 'ifc:doorup', S)
    for (x, z) in PIT:                                   # duct under the grate
        prop(x, FLOOR - 1, z, 'ifc:vent', E)
        wb.set(x, FLOOR - 2, z, EDGE)
    for x in range(1, 4):
        prop(x, Y1, 1, 'ifc:wires', S)                   # cable run on the back wall
    prop(4, Y1, 1, 'ifc:distributor1', S)
    for x in range(1, W):
        prop(x, Y1, 2, 'ifc:vent', E)                    # ventilation duct under the ceiling
    prop(2, Y1, 3, 'ifc:lamp1', E)
    prop(6, Y1, 3, 'ifc:lamp1', E)
    prop(3, Y0 + 2, 1, 'ifc:lamp2', S)                   # wall lamp
    for y in range(Y0, Y1 + 1):
        prop(7, y, 1, 'ifc:pipe', N)                     # gas pipe, floor to ceiling
    prop(DOOR_X + 1, Y0 + 1, 1, 'ifc:keypad', S)
    prop(DOOR_X, Y0 + 2, 1, 'ifc:signexitwall', S)
    prop(1, Y0, 4, 'ifc:fireex', WEST)
    prop(2, Y0, 2, 'ifc:crate4')
    prop(2, Y0 + 1, 2, 'ifc:cardboard', E)
    prop(3, Y0, 2, 'ifc:cardboard2', S)
    prop(4, Y0, 4, 'ifc:garbage5', N)
    prop(2, Y0, 5, 'ifc:garbage1', E)

    # --- layer 4: invisible collision
    for z in range(1, D + 1):
        wb.set(W, Y0 + 1, z, 'minecraft:barrier')
        count('barrier blocks')
    return wb


# =============================================================== NEW: GhostREMONT / LittleTiles
def new_opacity(name, meta):
    if name == 'minecraft:water':
        return 3
    if name.startswith('chisel:'):
        return 255
    return 0


def new_emission(name, meta):
    return 12 if name in ('trials:lampwall1a', 'trials:lamp1_fix') else 0


def build_new(template):
    pack = worldgen.Pack(template, new_opacity, new_emission)
    wb = worldgen.WorldBuilder(pack, biome=127)
    BRICK, DARK, STONE, TRIM, LIGHT, DUCT, GRATE = ('chisel:bricks2', 'chisel:andesite1:8', 'chisel:cobblestone:3',
                                                    'chisel:andesite:7', 'chisel:andesite:1', 'chisel:factory:1', 'chisel:glass:13')

    def lt(x, y, z, tiles, grid=16):
        lt_check_overlap(tiles, grid)
        wb.set(x, y, z, 'littletiles:blocklittletiles', 0, lt_te(pack, tiles, grid))
        count('detail blocks')
        count('boxes placed', sum(len(b) for _r, b in tiles))

    # --- layer 1: shell of Chisel-mod blocks
    wb.fill(0, FLOOR - 1, 0, W, FLOOR - 1, D, 'chisel:brownstone')
    wb.fill(0, FLOOR, 0, W, FLOOR, D, 'chisel:brownstone')
    wb.fill(1, FLOOR, 1, W, FLOOR, D, 'chisel:andesite', 11)
    wb.fill(0, Y0, 0, W, Y1, 0, 'chisel:bricks2')
    wb.fill(0, Y0, 1, 0, Y1, D, 'chisel:cobblestone', 3)
    wb.fill(0, CEIL, 0, W, CEIL, 3, 'chisel:andesite', 7)

    # --- layer 2: LittleTiles detail (each block is a list of boxes on a grid of 2, 8 or 16)
    for x in range(0, W + 1):
        if x in (DOOR_X - 1, DOOR_X, DOOR_X + 1):
            continue
        lt(x, Y0, 0, [(DARK, [(0, 0, 0, 2, 1, 2)]), (BRICK, [(0, 1, 0, 2, 2, 2)])], grid=2)     # dado, x69
        lt(x, Y1, 0, [(BRICK, [(0, 0, 0, 2, 1, 2)]), (DARK, [(0, 1, 0, 2, 2, 2)])], grid=2)     # frieze, x24
    # door frame: 2 px lining, exactly how GhostREMONT frames door1
    lt(DOOR_X - 1, Y0, 0, [(DARK, [(0, 0, 0, 14, 8, 16)]), (BRICK, [(0, 8, 0, 14, 16, 16)]), (TRIM, [(14, 0, 0, 16, 16, 16)])])
    lt(DOOR_X + 1, Y0, 0, [(DARK, [(2, 0, 0, 16, 8, 16)]), (BRICK, [(2, 8, 0, 16, 16, 16)]), (TRIM, [(0, 0, 0, 2, 16, 16)])])
    lt(DOOR_X - 1, Y0 + 1, 0, [(BRICK, [(0, 0, 0, 7, 8, 8)]), (TRIM, [(7, 0, 0, 8, 8, 8)])], grid=8)
    lt(DOOR_X + 1, Y0 + 1, 0, [(BRICK, [(1, 0, 0, 8, 8, 8)]), (TRIM, [(0, 0, 0, 1, 8, 8)])], grid=8)
    lt(DOOR_X, Y0 + 2, 0, [(TRIM, [(0, 2, 0, 8, 3, 8)]), (BRICK, [(0, 3, 0, 8, 8, 8)])], grid=8)
    for x in (DOOR_X - 1, DOOR_X, DOOR_X + 1):
        lt(x, Y1, 0, [(BRICK, [(0, 0, 0, 2, 1, 2)]), (DARK, [(0, 1, 0, 2, 2, 2)])], grid=2)
    for z in range(1, D + 1):
        lt(0, Y0, z, [(TRIM, [(0, 0, 0, 8, 5, 8)]), (STONE, [(0, 5, 0, 8, 8, 8)])], grid=8)       # x36
        lt(0, Y1, z, [(STONE, [(0, 0, 0, 2, 1, 2)]), (LIGHT, [(0, 1, 0, 2, 2, 2)])], grid=2)      # x38
    # floor grate with the duct drawn inside the same block, flange ring at the joint
    (x1, z1), (x2, z2) = PIT
    ring = [(15, 11, 4, 16, 12, 12), (15, 2, 3, 16, 3, 13), (15, 3, 12, 16, 12, 13), (15, 3, 3, 16, 12, 4)]
    lt(x1, FLOOR, z1, [(TRIM, [(0, 15, 0, 1, 16, 16), (1, 15, 0, 16, 16, 1), (1, 15, 15, 16, 16, 16)]),
                       (GRATE, [(1, 15, 1, 16, 16, 15)]),
                       (DUCT, [(0, 3, 4, 16, 11, 12)] + ring)])
    lt(x2, FLOOR, z2, [(TRIM, [(15, 15, 0, 16, 16, 16), (0, 15, 0, 15, 16, 1), (0, 15, 15, 15, 16, 16)]),
                       (GRATE, [(0, 15, 1, 15, 16, 15)]),
                       (DUCT, [(0, 3, 4, 16, 11, 12)])])
    # duct under the ceiling: an 8 px square box per block, collar every second block
    collar = [(15, 12, 4, 16, 13, 13), (15, 3, 3, 16, 13, 4), (15, 3, 4, 16, 4, 13), (15, 4, 12, 16, 12, 13)]
    for x in range(1, W):
        boxes = [(0, 4, 4, 16, 12, 12)] + (collar if x % 2 == 0 else [])
        lt(x, Y1, 2, [(DUCT, boxes)])
    # railing from 1 px rods of the duct material
    for z in range(1, D + 1):
        lt(W, Y0, z, [(DUCT, [(15, 0, 0, 16, 9, 1), (15, 0, 15, 16, 9, 16), (15, 8, 1, 16, 9, 15)])])

    # --- layer 3: prop blocks from the pack's mod
    def prop(x, y, z, name, meta=0, te=None):
        wb.set(x, y, z, name, meta, te)
        count('prop blocks')

    wb.fill(DOOR_X, Y0, -1, DOOR_X, Y0 + 1, -1, 'chisel:brownstone')  # blind stub behind the door
    wb.clear(DOOR_X, Y0, 0)
    wb.clear(DOOR_X, Y0 + 1, 0)
    prop(DOOR_X, Y0 + 1, 0, 'trials:door1', S, {'id': 'trials:tileentitydoor1', 'Items': worldgen.List([], 0), 'Lock': ''})
    for (x, z) in PIT:
        wb.set(x, FLOOR - 1, z, 'minecraft:water')
        wb.set(x, FLOOR - 2, z, 'chisel:brownstone')
    prop(1, Y1, 1, 'trials:pipes1', S)                   # pipe run under the ceiling ...
    prop(2, Y1, 1, 'trials:pipes3', S)                   # ... which rises into the ceiling around the lamp
    prop(3, Y1, 1, 'trials:lampwall1a', S)
    prop(4, Y1, 1, 'trials:pipes4', S)
    for x in range(5, W):
        prop(x, Y1, 1, 'trials:pipes1', S)
    prop(2, Y1, 3, 'trials:lamp1_fix', N)
    prop(6, Y1, 3, 'trials:lamp1_fix', N)
    prop(1, Y0, 3, 'trials:spipeb', E)                   # steam pipe on the left wall, floor to ceiling
    prop(1, Y0 + 1, 3, 'trials:spipevalve', E)
    prop(1, Y0 + 2, 3, 'trials:spipem', E)
    prop(1, Y1, 3, 'trials:spipet', E)
    prop(2, Y0 + 1, 1, 'trials:elpanel3', S)             # two blocks tall, placed in its upper block
    prop(DOOR_X + 1, Y0 + 1, 1, 'trials:fuseboxon', S)
    prop(DOOR_X, Y0 + 2, 1, 'trials:exitsign1', S)
    prop(7, Y0, 1, 'trials:fireex', S)
    prop(3, Y0, 2, 'trials:crate', N)
    prop(3, Y0 + 1, 2, 'trials:cardboard', E)
    prop(4, Y0, 2, 'trials:cardboards1', S)
    prop(4, Y0, 4, 'trials:rocks1', S)
    prop(2, Y0, 5, 'trials:trashfloor2', E)

    # --- layer 4: invisible collision, as a thin LittleTiles pane instead of a full barrier block
    for z in range(1, D + 1):
        lt(W, Y0 + 1, z, [('minecraft:barrier', [(7, 0, 0, 8, 8, 8)])], grid=8)
        stats['detail blocks'] -= 1
        stats['boxes placed'] -= 1
        count('barrier blocks')
    return wb


WORLDS = {
    'old': {
        'template': '/tmp/explore/infected/INFECTED_v1.1 (DISCORD)/КАРТА/INFCTD',
        'folder': 'NZ_style_OLD_ChiselsAndBits',
        'name': 'NZ style - OLD (Chisels & Bits)',
        'build': build_old,
        'genopts': '3;minecraft:air;1',
    },
    'new': {
        'template': '/tmp/explore/ghost/GhostREMONT_v0.3.1/.minecraft/saves/trs',
        'folder': 'NZ_style_NEW_LittleTiles',
        'name': 'NZ style - NEW (LittleTiles)',
        'build': build_new,
        'genopts': '3;minecraft:air;127',
    },
}


def main(out_root, which=('old', 'new'), templates=None):
    summary = {}
    for key in which:
        cfg = WORLDS[key]
        stats.clear()
        template = (templates or {}).get(key, cfg['template'])
        wb = cfg['build'](template)
        out = os.path.join(out_root, cfg['folder'])
        res = wb.write(out, cfg['name'], SPAWN, PLAYER_POS, PLAYER_ROT, cfg['genopts'])
        full = sum(1 for p in wb.blocks if p not in wb.tes) - stats.get('prop blocks', 0) + (1 if key == 'new' else 0)
        summary[key] = dict(stats, **{'all blocks': len(wb.blocks), 'tile entities': len(wb.tes), 'folder': out}, **res)
        size = sum(os.path.getsize(os.path.join(dp, f)) for dp, _d, fs in os.walk(out) for f in fs)
        summary[key]['bytes on disk'] = size
        print('%s: %s' % (key, ', '.join('%s=%s' % kv for kv in summary[key].items())))
    return summary


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '/tmp/explore/out')
