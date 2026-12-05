"""Measure the two delivered worlds and check they are reproducible from make_worlds.py."""
import json
import os
import sys
import zlib

sys.path.insert(0, '/tmp/explore/build')
import cnb
import make_worlds
import mcworld
import nbtrw

OUT, CHECK = '/tmp/explore/out', '/tmp/explore/out_check'
gen = make_worlds.main(CHECK)
res = {}
for key in ('old', 'new'):
    folder = make_worlds.WORLDS[key]['folder']
    w = mcworld.World(os.path.join(OUT, folder))
    w2 = mcworld.World(os.path.join(CHECK, folder))
    names, tes, same, total = {}, [], 0, 0
    for cx, cz, ch in w.all_chunks():
        if ch is None:
            continue
        total += 1
        ch2 = w2.chunk(cx, cz)
        if ch2 is not None and ch2['level'] == ch['level']:
            same += 1
        tes += list(ch['tes'].items())
        for sy in ch['sections']:
            for i in range(4096):
                x, y, z = cx * 16 + (i & 15), sy * 16 + (i >> 8), cz * 16 + ((i >> 4) & 15)
                n, m = w.name(x, y, z)
                if n != 'minecraft:air':
                    names[n] = names.get(n, 0) + 1
    r = {'chunks': total, 'chunks identical to a fresh generator run': same, 'non-air blocks': sum(names.values()),
         'distinct block types': len(names), 'tile entities': len(tes)}
    raw = comp = units = 0
    detail = 0
    palette = set()
    te_ids = {}
    for pos, t in tes:
        te_ids[t['id']] = te_ids.get(t['id'], 0) + 1
        b = nbtrw.dumps(t)
        if 'X' in t:                                   # Chisels & Bits voxel blob
            d = cnb.decode(t['X'])
            units += sum(1 for v in d['values'] if v)
            palette |= {v for v in d['values'] if v}
        elif 'content' in t:                           # LittleTiles boxes
            barrier_only = True
            for tile in t['content']['tiles']:
                blk = tile['block']
                if blk != 'minecraft:barrier':
                    barrier_only = False
                    units += len(tile['boxes']) if 'boxes' in tile else 1
                    palette.add(blk)
            if barrier_only:
                continue
        else:
            continue
        detail += 1
        raw += len(b)
        comp += len(zlib.compress(b, 6))
    r.update({'detail blocks': detail, 'detail units (bits or boxes)': units, 'materials used inside detail': len(palette),
              'detail NBT bytes': raw, 'detail NBT bytes zlib': comp, 'te ids': te_ids,
              'bytes on disk': sum(os.path.getsize(os.path.join(dp, f)) for dp, _d, fs in os.walk(w.path) for f in fs),
              'top blocks': sorted(names.items(), key=lambda kv: -kv[1])[:14]})
    res[key] = r
json.dump({'generator': {k: {a: b for a, b in v.items() if a != 'folder'} for k, v in gen.items()}, 'measured': res},
          open('/tmp/explore/build/measure.json', 'w'), indent=1, default=str)
for key in ('old', 'new'):
    print('==', key)
    for k, v in res[key].items():
        print('  %-42s %s' % (k, v))
