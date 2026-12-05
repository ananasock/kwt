"""Chisels & Bits (1.12.2, v14.x) voxel blob codec: the 'X' byte array of a chiselled-block tile entity.

Layout (after zlib inflate): varint version(0=compact) | varint palette size | varint state ids... |
varint byteOffset | varint byteCount | big-endian 32-bit words. Each of the 4096 voxels is a palette index,
written MSB first, bit i of the stream living in word i//32 at bit (i%32) from the LSB. Leading and trailing
all-zero words are dropped (byteOffset = 4 * number of leading zero words).
"""
import struct
import zlib

DIM = 16
N = DIM * DIM * DIM


def _vr(buf, p):
    v = 0
    shift = 0
    while True:
        b = buf[p]
        p += 1
        v |= (b & 0x7F) << shift
        if not b & 0x80:
            return v, p
        shift += 7


def _vw(v):
    out = bytearray()
    while True:
        b = v & 0x7F
        v >>= 7
        if v:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def bits_for(types):
    return max((types - 1).bit_length(), 1)


def decode(x):
    raw = zlib.decompress(bytes(x))
    p = 0
    version, p = _vr(raw, p)
    if version != 0:
        raise ValueError('unsupported blob version %d' % version)
    types, p = _vr(raw, p)
    palette = []
    for _ in range(types):
        s, p = _vr(raw, p)
        palette.append(s)
    byte_off, p = _vr(raw, p)
    nbytes, p = _vr(raw, p)
    data = raw[p:p + nbytes]
    nints = len(data) // 4
    ints = struct.unpack('>%dI' % nints, data[:nints * 4])
    int_off = byte_off // 4
    bp = bits_for(types)
    # one big integer holding the whole stream, bit i = stream bit i
    big = 0
    for i, w in enumerate(ints):
        big |= w << (32 * (i + int_off))
    values = [0] * N
    mask_cache = {}
    for v in range(N):
        chunk = (big >> (v * bp)) & ((1 << bp) - 1)
        idx = mask_cache.get(chunk)
        if idx is None:
            # stream order is MSB first, so reverse the bp-bit group
            idx = 0
            for k in range(bp):
                if (chunk >> k) & 1:
                    idx |= 1 << (bp - 1 - k)
            mask_cache[chunk] = idx
        values[v] = palette[idx] if idx < types else -1
    return {'version': version, 'palette': palette, 'values': values, 'byte_off': byte_off,
            'nbytes': nbytes, 'slack': len(raw) - p - nbytes, 'rawlen': len(raw)}


def encode(values, palette=None):
    """values: 4096 state ids in blob index order; palette: optional explicit order."""
    if palette is None:
        palette = []
        seen = set()
        for v in values:
            if v not in seen:
                seen.add(v)
                palette.append(v)
    index = {s: i for i, s in enumerate(palette)}
    bp = bits_for(len(palette))
    rev = {}
    for i in range(len(palette)):
        r = 0
        for k in range(bp):
            if (i >> k) & 1:
                r |= 1 << (bp - 1 - k)
        rev[i] = r
    big = 0
    for v in range(N):
        big |= rev[index[values[v]]] << (v * bp)
    nints = (N * bp + 31) // 32
    ints = [(big >> (32 * i)) & 0xFFFFFFFF for i in range(nints)]
    live = [i for i, w in enumerate(ints) if w]
    if live:
        first, last = live[0], live[-1]
        payload = struct.pack('>%dI' % (last - first + 1), *ints[first:last + 1])
        byte_off = first * 4
    else:
        payload = b''
        byte_off = 0
    head = _vw(0) + _vw(len(palette)) + b''.join(_vw(s) for s in palette) + _vw(byte_off) + _vw(len(payload))
    return zlib.compress(head + payload)


# index order of the blob array: i = x | y << 4 | z << 8 (confirmed against the 's' side flags of real data)
def idx(x, y, z):
    return x | (y << 4) | (z << 8)


def side_flags(values):
    """Bit per EnumFacing ordinal (D,U,N,S,W,E) set when that outer layer is completely non-air."""
    f = 0
    r = range(DIM)
    if all(values[idx(x, 0, z)] for x in r for z in r):
        f |= 1
    if all(values[idx(x, 15, z)] for x in r for z in r):
        f |= 2
    if all(values[idx(x, y, 0)] for x in r for y in r):
        f |= 4
    if all(values[idx(x, y, 15)] for x in r for y in r):
        f |= 8
    if all(values[idx(0, y, z)] for y in r for z in r):
        f |= 16
    if all(values[idx(15, y, z)] for y in r for z in r):
        f |= 32
    return f


def boxes_of(values, state):
    """Greedy decomposition of one material's voxels into boxes [x0,y0,z0,x1,y1,z1) (for descriptions)."""
    used = set()
    out = []
    cells = [(x, y, z) for y in range(DIM) for z in range(DIM) for x in range(DIM) if values[idx(x, y, z)] == state]
    cellset = set(cells)
    for (x, y, z) in cells:
        if (x, y, z) in used:
            continue
        x1 = x
        while x1 + 1 < DIM and (x1 + 1, y, z) in cellset and (x1 + 1, y, z) not in used:
            x1 += 1
        z1 = z
        while z1 + 1 < DIM and all((xx, y, z1 + 1) in cellset and (xx, y, z1 + 1) not in used for xx in range(x, x1 + 1)):
            z1 += 1
        y1 = y
        while y1 + 1 < DIM and all((xx, y1 + 1, zz) in cellset and (xx, y1 + 1, zz) not in used
                                   for xx in range(x, x1 + 1) for zz in range(z, z1 + 1)):
            y1 += 1
        for xx in range(x, x1 + 1):
            for yy in range(y, y1 + 1):
                for zz in range(z, z1 + 1):
                    used.add((xx, yy, zz))
        out.append((x, y, z, x1 + 1, y1 + 1, z1 + 1))
    return out
