"""Count Chisels & Bits and LittleTiles blocks in each real save (context for the old/new comparison)."""
import json
import sys
import time

sys.path.insert(0, '/tmp/explore/build')
import mcworld

out = {}
for key in ('lab', 'blizzard', 'infected', 'winter', 'knock', 'ghost'):
    t0 = time.time()
    w = mcworld.open_world(key)
    cnb_n = lt_n = lt_boxes = chunks = 0
    grids = {}
    for cx, cz, ch in w.all_chunks():
        if ch is None:
            continue
        chunks += 1
        for t in ch['tes'].values():
            tid = str(t.get('id', ''))
            if 'chiselsandbits' in tid:
                cnb_n += 1
            elif 'littletiles' in tid:
                lt_n += 1
                g = int(t.get('grid', 16))
                grids[g] = grids.get(g, 0) + 1
                c = t.get('content')
                if c and 'tiles' in c:
                    for tile in c['tiles']:
                        lt_boxes += len(tile['boxes']) if 'boxes' in tile else 1
    out[key] = {'chunks': chunks, 'cnb_blocks': cnb_n, 'lt_blocks': lt_n, 'lt_boxes': lt_boxes, 'lt_grids': grids}
    print('%-9s chunks=%-6d C&B=%-6d LT=%-6d LT boxes=%-6d grids=%s (%.0fs)' % (key, chunks, cnb_n, lt_n, lt_boxes, dict(sorted(grids.items())), time.time() - t0), flush=True)
json.dump(out, open('/tmp/explore/build/count_detail.json', 'w'), indent=1)
