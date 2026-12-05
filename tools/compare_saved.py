"""Compare a generated world with the copy the real game loaded and saved again."""
import sys

sys.path.insert(0, '/tmp/explore/build')
import mcworld
import nbtrw

gen, saved = mcworld.World(sys.argv[1]), mcworld.World(sys.argv[2])
blocks_same = blocks_diff = 0
te_same = te_diff = te_missing = 0
extra = 0
diffs = []
light_diff = 0
light_cells = 0
rewritten = chunks = 0
for cx, cz, ch in gen.all_chunks():
    sch = saved.chunk(cx, cz)
    if sch is None:
        print('chunk %d,%d missing in saved copy' % (cx, cz))
        continue
    # a chunk the game wrote back differs somewhere in its raw NBT (timestamps at least)
    chunks += 1
    if sch['level'] != ch['level']:
        rewritten += 1
    for sy, s in ch['sections'].items():
        t = sch['sections'].get(sy)
        for i in range(4096):
            x, y, z = cx * 16 + (i & 15), sy * 16 + (i >> 8), cz * 16 + ((i >> 4) & 15)
            a = gen.block(x, y, z)
            b = saved.block(x, y, z)
            if a != (0, 0) or b != (0, 0):
                if a == b:
                    blocks_same += 1
                else:
                    blocks_diff += 1
                    if len(diffs) < 8:
                        diffs.append('block %s: generated %s, saved %s' % ((x, y, z), gen.name(x, y, z), saved.name(x, y, z)))
            la, lb = gen.light(x, y, z), saved.light(x, y, z)
            if la is not None and lb is not None:
                light_cells += 1
                if la != lb:
                    light_diff += 1
    for pos, te in ch['tes'].items():
        other = sch['tes'].get(pos)
        if other is None:
            te_missing += 1
            diffs.append('tile entity %s missing after save' % (pos,))
        elif nbtrw.dumps(dict(sorted(te.items()))) == nbtrw.dumps(dict(sorted(other.items()))):
            te_same += 1
        else:
            te_diff += 1
            if len(diffs) < 8:
                diffs.append('TE %s differs: %s -> %s' % (pos, nbtrw.snbt(te, 60)[:150], nbtrw.snbt(other, 60)[:150]))
    extra += len(set(sch['tes']) - set(ch['tes']))
    if int(sch['level'].get('LightPopulated', 0)) != 1:
        diffs.append('chunk %d,%d LightPopulated=%s after save' % (cx, cz, sch['level'].get('LightPopulated')))
print('chunks %d, written back by the game %d | blocks identical %d, changed %d | tile entities identical %d, changed %d, missing %d, added by game %d | light cells %d, changed %d' % (
    chunks, rewritten, blocks_same, blocks_diff, te_same, te_diff, te_missing, extra, light_cells, light_diff))
for d in diffs[:10]:
    print('  ' + d[:330])
