"""List every block type and every material used inside detail blocks for the two delivered worlds,
plus the last-played date of each real save."""
import datetime
import os
import sys

sys.path.insert(0, '/tmp/explore/build')
import cnb
import make_worlds
import mcworld
import nbtrw

for key in ('old', 'new'):
    w = mcworld.World('/tmp/explore/out/' + make_worlds.WORLDS[key]['folder'])
    names, pal = {}, {}
    for cx, cz, ch in w.all_chunks():
        if ch is None:
            continue
        for sy in ch['sections']:
            for i in range(4096):
                n, m = w.name(cx * 16 + (i & 15), sy * 16 + (i >> 8), cz * 16 + ((i >> 4) & 15))
                if n != 'minecraft:air':
                    names[n] = names.get(n, 0) + 1
        for t in ch['tes'].values():
            if 'X' in t:
                for v in set(cnb.decode(t['X'])['values']):
                    if v:
                        nm = '%s:%d' % (w.id2name.get(v & 4095, v & 4095), v >> 12)
                        pal[nm] = pal.get(nm, 0) + 1
            elif 'content' in t:
                for tile in t['content']['tiles']:
                    b = str(tile['block'])
                    pal[b] = pal.get(b, 0) + (len(tile['boxes']) if 'boxes' in tile else 1)
    print(key, 'blocks:', ', '.join('%s x%d' % kv for kv in sorted(names.items(), key=lambda kv: -kv[1])))
    print(key, 'detail materials:', ', '.join('%s x%d' % kv for kv in sorted(pal.items(), key=lambda kv: -kv[1])))
print('--- last played of the real saves')
for k, p in mcworld.WORLDS.items():
    d = nbtrw.load_gz(os.path.join(p, 'level.dat'))[1]['Data']
    when = datetime.datetime.fromtimestamp(int(d['LastPlayed']) / 1000, datetime.timezone.utc).strftime('%Y-%m-%d')
    print('%-9s %s  name=%r' % (k, when, str(d['LevelName'])))
