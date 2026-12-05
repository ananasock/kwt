"""Type-preserving NBT reader/writer plus Anvil region read/write (Minecraft 1.12.2). No third-party deps."""
import gzip
import io
import struct
import time
import zlib


class Byte(int):
    tid = 1


class Short(int):
    tid = 2


class Int(int):
    tid = 3


class Long(int):
    tid = 4


class Float(float):
    tid = 5


class Double(float):
    tid = 6


class ByteArray(bytes):
    tid = 7


class List(list):
    tid = 9

    def __init__(self, items=(), etype=0):
        super().__init__(items)
        self.etype = etype


class IntArray(tuple):
    tid = 11


class LongArray(tuple):
    tid = 12


def tid_of(v):
    if isinstance(v, str):
        return 8
    if isinstance(v, dict):
        return 10
    t = getattr(v, 'tid', None)
    if t is None:
        raise TypeError('untyped NBT value %r (%s)' % (v, type(v).__name__))
    return t


class _R:
    __slots__ = ('d', 'p')

    def __init__(self, d):
        self.d = d
        self.p = 0

    def take(self, n):
        b = self.d[self.p:self.p + n]
        if len(b) != n:
            raise EOFError('truncated NBT')
        self.p += n
        return b


def _read(r, t):
    if t == 1:
        return Byte(struct.unpack('>b', r.take(1))[0])
    if t == 2:
        return Short(struct.unpack('>h', r.take(2))[0])
    if t == 3:
        return Int(struct.unpack('>i', r.take(4))[0])
    if t == 4:
        return Long(struct.unpack('>q', r.take(8))[0])
    if t == 5:
        return Float(struct.unpack('>f', r.take(4))[0])
    if t == 6:
        return Double(struct.unpack('>d', r.take(8))[0])
    if t == 7:
        n = struct.unpack('>i', r.take(4))[0]
        return ByteArray(r.take(n))
    if t == 8:
        n = struct.unpack('>H', r.take(2))[0]
        return r.take(n).decode('utf-8', 'surrogatepass')
    if t == 9:
        et = r.take(1)[0]
        n = struct.unpack('>i', r.take(4))[0]
        return List([_read(r, et) for _ in range(n)], et)
    if t == 10:
        out = {}
        while True:
            tt = r.take(1)[0]
            if tt == 0:
                return out
            n = struct.unpack('>H', r.take(2))[0]
            name = r.take(n).decode('utf-8', 'surrogatepass')
            out[name] = _read(r, tt)
    if t == 11:
        n = struct.unpack('>i', r.take(4))[0]
        return IntArray(struct.unpack('>%di' % n, r.take(4 * n)))
    if t == 12:
        n = struct.unpack('>i', r.take(4))[0]
        return LongArray(struct.unpack('>%dq' % n, r.take(8 * n)))
    raise ValueError('bad tag id %d at %d' % (t, r.p))


def _write(o, v):
    t = tid_of(v)
    if t == 1:
        o.write(struct.pack('>b', v))
    elif t == 2:
        o.write(struct.pack('>h', v))
    elif t == 3:
        o.write(struct.pack('>i', v))
    elif t == 4:
        o.write(struct.pack('>q', v))
    elif t == 5:
        o.write(struct.pack('>f', v))
    elif t == 6:
        o.write(struct.pack('>d', v))
    elif t == 7:
        o.write(struct.pack('>i', len(v)))
        o.write(bytes(v))
    elif t == 8:
        b = v.encode('utf-8', 'surrogatepass')
        o.write(struct.pack('>H', len(b)))
        o.write(b)
    elif t == 9:
        et = v.etype
        if len(v) and not et:
            et = tid_of(v[0])
        o.write(bytes([et]))
        o.write(struct.pack('>i', len(v)))
        for e in v:
            if tid_of(e) != et:
                raise TypeError('list element type %d != %d' % (tid_of(e), et))
            _write(o, e)
    elif t == 10:
        for k, x in v.items():
            o.write(bytes([tid_of(x)]))
            kb = k.encode('utf-8', 'surrogatepass')
            o.write(struct.pack('>H', len(kb)))
            o.write(kb)
            _write(o, x)
        o.write(b'\x00')
    elif t == 11:
        o.write(struct.pack('>i', len(v)))
        o.write(struct.pack('>%di' % len(v), *v))
    elif t == 12:
        o.write(struct.pack('>i', len(v)))
        o.write(struct.pack('>%dq' % len(v), *v))


def loads(data):
    """Raw (uncompressed) NBT bytes -> (root_name, compound)."""
    r = _R(data)
    t = r.take(1)[0]
    if t != 10:
        raise ValueError('root is not a compound')
    n = struct.unpack('>H', r.take(2))[0]
    name = r.take(n).decode('utf-8')
    return name, _read(r, 10)


def dumps(root, name=''):
    o = io.BytesIO()
    o.write(b'\x0a')
    nb = name.encode('utf-8')
    o.write(struct.pack('>H', len(nb)))
    o.write(nb)
    _write(o, root)
    return o.getvalue()


def load_gz(path):
    with open(path, 'rb') as f:
        return loads(gzip.decompress(f.read()))


def save_gz(path, root, name=''):
    with open(path, 'wb') as f:
        # mtime=0 keeps output reproducible
        with gzip.GzipFile(fileobj=f, mode='wb', mtime=0) as g:
            g.write(dumps(root, name))


# ---------------------------------------------------------------- regions

def read_region(path):
    """-> {(local_x, local_z): compound} for every chunk in the file."""
    out = {}
    with open(path, 'rb') as f:
        data = f.read()
    if len(data) < 8192:
        return out
    for i in range(1024):
        off = int.from_bytes(data[i * 4:i * 4 + 3], 'big')
        cnt = data[i * 4 + 3]
        if not off or not cnt:
            continue
        s = off * 4096
        ln = struct.unpack('>I', data[s:s + 4])[0]
        comp = data[s + 4]
        raw = data[s + 5:s + 4 + ln]
        raw = zlib.decompress(raw) if comp == 2 else gzip.decompress(raw)
        out[(i % 32, i // 32)] = loads(raw)[1]
    return out


def write_region(path, chunks, timestamp=None):
    """chunks: {(local_x, local_z): compound (the chunk root, containing 'Level')}"""
    ts = int(time.time()) if timestamp is None else timestamp
    loc = bytearray(4096)
    tim = bytearray(4096)
    body = bytearray()
    sector = 2
    for (lx, lz), root in sorted(chunks.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        comp = zlib.compress(dumps(root), 6)
        blob = struct.pack('>I', len(comp) + 1) + b'\x02' + comp
        n = (len(blob) + 4095) // 4096
        if n > 255:
            raise ValueError('chunk too large')
        blob += b'\x00' * (n * 4096 - len(blob))
        i = lx + lz * 32
        loc[i * 4:i * 4 + 3] = sector.to_bytes(3, 'big')
        loc[i * 4 + 3] = n
        tim[i * 4:i * 4 + 4] = struct.pack('>I', ts)
        body += blob
        sector += n
    with open(path, 'wb') as f:
        f.write(bytes(loc) + bytes(tim) + bytes(body))


# ---------------------------------------------------------------- helpers

def nib_get(arr, i):
    b = arr[i >> 1]
    return (b >> 4) if (i & 1) else (b & 15)


def nib_set(arr, i, v):
    j = i >> 1
    if i & 1:
        arr[j] = (arr[j] & 0x0F) | ((v & 15) << 4)
    else:
        arr[j] = (arr[j] & 0xF0) | (v & 15)


def snbt(v, maxlen=10 ** 9):
    """Readable SNBT-ish rendering (for inspection only)."""
    t = tid_of(v)
    if t == 10:
        return '{' + ','.join('%s:%s' % (k, snbt(x, maxlen)) for k, x in v.items()) + '}'
    if t == 9:
        return '[' + ','.join(snbt(x, maxlen) for x in v) + ']'
    if t == 8:
        s = v if len(v) <= maxlen else v[:maxlen] + '…'
        return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'
    if t == 7:
        return '[B;%d bytes]' % len(v)
    if t == 11:
        return '[I;' + ','.join(str(x) for x in v) + ']'
    if t == 12:
        return '[L;%d longs]' % len(v)
    if t == 1:
        return '%db' % v
    if t == 2:
        return '%ds' % v
    if t == 4:
        return '%dL' % v
    if t == 5:
        return '%gf' % v
    if t == 6:
        return '%gd' % v
    return str(int(v))
