"""Prop library. Every function returns a Prop authored in model px with its front toward -z;
local +x is on the viewer's left when looking at the front. Sizes come from the frame metrology
described in docs/SCENE.md."""
import math

import numpy as np
from PIL import Image

from . import mats as M
from .core import Img, Prop, Solid, Tile

BUCKET_WHITE = Solid("#cfc6ae")
BUCKET_RED = Solid("#b8382c")
CHIP = [Solid("#e48412"), Solid("#f0a028"), Solid("#cd690a"), Solid("#fabe46")]


def pix(rows, palette):
    """Pixel art from strings: each character indexes `palette` (hex or rgb)."""
    from .core import rgb
    arr = np.array([[rgb(palette[c]) for c in row] for row in rows], dtype=np.uint8)
    return Img(Image.fromarray(arr, "RGB"))


def mound(p, x0, y0, z0, top, mat, support=None):
    """Terraced heap. `top[j][i]` is the surface height at column (x0+i, z0+j); cloth is only
    built above `support[j][i]` (default 0), both relative to y0."""
    top = np.asarray(top, dtype=int)
    sup = np.zeros_like(top) if support is None else np.asarray(support, dtype=int)
    nz, nx = top.shape
    for y in range(int(top.max())):
        solid = (top > y) & (sup <= y)
        for j in range(nz):
            i = 0
            while i < nx:
                if not solid[j, i]:
                    i += 1
                    continue
                i0 = i
                while i < nx and solid[j, i]:
                    i += 1
                p.box(x0 + i0, y0 + y, z0 + j, x0 + i, y0 + y + 1, z0 + j + 1, mat)
    return p


# --------------------------------------------------------------------------- small props

def bucket(name="bucket", chips=True, striped=False):
    """Small tapered paper bucket, octagonal: white axis faces, red diagonal faces.
    Stands on y=2 with its axis at x=z=8 (centre of a cell). ~6 px tall, 4 px base, 5.6 px top."""
    p = Prop(name, collide=False, sound="wool", label="Snack Bucket")
    n = 12
    y0, h = 2.0, 5.6
    for i in range(n):
        ya, yb = y0 + h * i / n, y0 + h * (i + 1) / n
        a = 2.0 + 0.8 * (i + 0.5) / n  # half width
        b = a * 0.42  # half length of the flat faces
        m = (a + b) / 2
        band = BUCKET_WHITE if i in (0, n - 1) else BUCKET_RED
        flat = BUCKET_RED if striped and i not in (0, n - 1) else BUCKET_WHITE
        top = dict(up=BUCKET_WHITE) if i == n - 1 else dict(up=None)
        bottom = dict(down=BUCKET_WHITE) if i == 0 else dict(down=None)
        p.box(8 - a, ya, 8 - b, 8 + a, yb, 8 + b, BUCKET_WHITE, north=band, south=band, **top, **bottom)
        p.box(8 - b, ya, 8 - a, 8 + b, yb, 8 + a, BUCKET_WHITE, east=band, west=band, north=flat, south=flat,
              **top, **bottom)
        p.box(8 - m, ya, 8 - m, 8 + m, yb, 8 + m, band if not striped else BUCKET_WHITE, **top, **bottom)
    a, yr = 3.05, y0 + h - 0.35
    b, m = a * 0.42, a * 0.71
    for dx, dz in ((a, b), (b, a), (m, m)):
        p.box(8 - dx, yr, 8 - dz, 8 + dx, yr + 0.6, 8 + dz, BUCKET_WHITE)
    if not striped:
        p.box(7.1, y0 + 0.35, 8 - 2.1, 8.9, y0 + 0.95, 8 - 2.0, Solid("#1c1c1e"))
    if chips:
        fill_y = yr + 0.2
        p.box(8 - 2.2, fill_y - 0.6, 8 - 2.2, 8 + 2.2, fill_y + 0.25, 8 + 2.2, CHIP[2], down=None)
        rng = np.random.default_rng(7)
        for k in range(22):
            ang, rad = rng.uniform(0, 2 * math.pi), rng.uniform(0, 2.1)
            cx, cz = rad * math.cos(ang), rad * math.sin(ang)
            w, d, t = rng.uniform(1.0, 1.9), rng.uniform(0.7, 1.3), rng.uniform(0.22, 0.34)
            lift = fill_y + 0.2 + rng.uniform(0.0, 1.0) * (1 - rad / 2.6)
            axis = "xzy"[k % 3]
            angle = [22.5, -22.5, 45, -45][int(rng.integers(4))]
            p.box(8 + cx - w / 2, lift, 8 + cz - d / 2, 8 + cx + w / 2, lift + t, 8 + cz + d / 2,
                  CHIP[int(rng.integers(len(CHIP)))], rot=(axis, angle))
    return p


MUG_PAL = {"w": "#e6e6e2", "r": "#d8504a", "y": "#e8c83c", "g": "#58b060", "b": "#4c8ad0", "p": "#a060c0",
           "o": "#e88a30", "k": "#3a3026", "c": "#58c0c8"}


def color_mug(name="color_mug", art_side="east"):
    """White cube mug with a patchwork of coloured squares on one side and a square handle."""
    p = Prop(name, collide=False, sound="stone", label="Patchwork Mug")
    art = pix(["wwwww", "wrygw", "wbopw", "wcyrw", "wgbpw", "wwwww"], MUG_PAL)
    w = Solid(MUG_PAL["w"])
    p.box(6, 0, 6, 10.5, 5.5, 10.5, w, **{art_side: art})
    p.box(6.5, 5.0, 6.5, 10, 5.52, 10, Solid(MUG_PAL["k"]), down=None)
    # handle on the front
    p.box(7.6, 1.2, 4.6, 8.9, 4.2, 5.2, w)
    p.box(7.6, 3.4, 5.2, 8.9, 4.2, 6, w)
    p.box(7.6, 1.2, 5.2, 8.9, 2.0, 6, w)
    return p


def pizza_box(name="pizza_box"):
    p = Prop(name, collide=False, label="Pizza Box")
    rows = ["wwwwwwwwwwwwwwww", "wwwwwwwwwwwwwwww", "wwrwwwwwrrwwwwww", "wwwwwwrwwrwwwrww", "wwwrrwwwwwwwrrww",
            "wwwwrwwrrwwwwwww", "wwwwwwwwrrrwwwww", "wgwwwwwwwwrwwrww", "wwwwrwwwwwwwwwww", "wwwwwwwywwwrwwww",
            "wwgwwwwwwwwwwwww", "wwwwwrwwwgwwwwww", "wwwwwwwwwwwwrwww", "wwwwwwwwwwwwwwww", "wwwwwwwwwwwwwwww",
            "wwwwwwwwwwwwwwww"]
    art = pix(rows, {"w": "#d9d2c2", "r": "#c0553a", "g": "#7a9a4a", "y": "#d8b048"})
    p.box(0, 0, 0, 16, 1.0, 16, Solid("#cfc8b8"), up=art)
    return p


def remote(name="remote"):
    p = Prop(name, collide=False, label="Remote")
    p.box(7.3, 0, 6.2, 8.7, 0.6, 9.8, Solid("#2a2b2e"), up=pix(["kk", "rk", "kk", "gg", "kk", "kk"],
                                                               {"k": "#2a2b2e", "r": "#a03a34", "g": "#55585c"}))
    return p


def crumbs(name, colors, n, spread, seed, size=(0.8, 1.6)):
    """Loose 1 px-ish cubes scattered on the floor."""
    p = Prop(name, collide=False, label=name.replace("_", " ").title())
    rng = np.random.default_rng(seed)
    for _ in range(n):
        s = rng.uniform(*size)
        x, z = rng.uniform(0, spread[0] - s), rng.uniform(0, spread[1] - s)
        p.box(x, 0, z, x + s, s * rng.uniform(0.6, 1.0), z + s, colors[int(rng.integers(len(colors)))])
    return p


# --------------------------------------------------------------------------- kitchen

def fridge(width=11.4):
    """Slim two-door fridge, 12 deep (x) and `width` wide (z), doors on the front (-z)."""
    p = Prop("fridge", sound="metal", label="Fridge")
    p.box(0, 0, 0.6, 11, 32, width, M.FRIDGE_BODY)
    p.box(0, 23.5, 0.2, 11, 24.2, 0.6, M.FRIDGE_TRIM)
    p.box(0, 24.2, 0, 12, 32, 0.6, M.FRIDGE_DOOR)  # freezer door, proud of the body on the open side
    p.box(0, 0.5, 0, 11.6, 23.5, 0.6, M.FRIDGE_DOOR)
    p.box(5.0, 25.9, -0.12, 6.2, 30.0, 0, M.GREY)
    p.box(5.0, 17.9, -0.12, 6.2, 21.6, 0, M.GREY)
    return p


def fridge_rack(width=11.4):
    """Wooden two-level rack on top of the fridge with storage boxes (y=0 is the fridge top)."""
    p = Prop("fridge_rack", label="Storage Rack")
    for y in (4, 12):
        p.box(0, y, 0, 12, y + 1, width, M.WOOD, down=M.WOOD_DK)
    for x, z in ((11.2, width - 0.8), (11.2, 0), (0, width - 0.8), (0, 0)):
        p.box(x, 0, z, x + 0.8, 13, z + 0.8, M.WOOD)
    p.box(2, 5, 2, 6, 9, 6, M.WHITE2)
    p.box(6.5, 5, 3, 10, 8, 7.5, M.OFFWHITE)
    p.box(3, 9, 3, 5.5, 11, 5.5, M.WHITE)
    p.box(2, 13, 1.5, 9, 16.5, 7, M.GREY)
    p.box(3, 16.5, 2.5, 7.5, 18.5, 6, M.OFFWHITE)
    return p


def base_cabinet(kind="drawers"):
    """16 wide, 12 deep, 15 high floor unit."""
    p = Prop("cabinet_" + kind, label="Kitchen " + kind.title())
    p.box(0, 1.5, 0.5, 16, 15, 12, M.CAB_DARK)
    p.box(0.5, 0, 1.5, 15.5, 1.5, 12, M.CAB_DARK2)
    if kind == "oven":
        p.box(0.4, 12.6, 0, 15.6, 14.6, 0.5, M.DARK)
        for x in (2.5, 5, 11, 13.5):
            p.box(x - 0.5, 13.1, -0.25, x + 0.5, 14.1, 0, M.CAB_HANDLE)
        p.box(0.4, 1.8, 0, 15.6, 12.2, 0.5, M.CAB_DARK2)
        p.box(2, 3.2, -0.05, 14, 9.6, 0, M.BLACK)
        p.box(2, 10.8, -0.6, 14, 11.3, 0, M.CAB_HANDLE)
    else:
        for y1, y2 in ((1.8, 5.6), (6.0, 10.0), (10.4, 14.6)):
            p.box(0.4, y1, 0, 15.6, y2, 0.5, M.CAB_DARK)
            p.box(3, y2 - 1.0, -0.3, 13, y2 - 0.5, 0, M.CAB_HANDLE)
    return p


def counter(length=64):
    p = Prop("counter", label="Counter Top")
    p.box(0, 0, 0, length, 1, 13, M.COUNTER)
    return p


def backsplash(length=64, height=12.4):
    p = Prop("backsplash", collide=False, sound="stone", label="Backsplash")
    p.box(0, 0, 0, length, height, 0.3, M.BACKSPLASH)
    return p


def wall_cabinet(width=16, height=13.4, tray=True):
    p = Prop(f"wall_cabinet_{int(width)}", label="Wall Cabinet")
    p.box(0, 0, 0.4, width, height, 7, M.KITCHEN_CAB_BODY, up=M.KITCHEN_CAB_TOP)
    p.box(0.3, 0.3, 0, width - 0.3, height - 0.3, 0.4, M.KITCHEN_CAB_FRONT,
          up=M.KITCHEN_CAB_TOP)
    p.box(2, 0.9, -0.1, width - 2, 1.7, 0, M.SLOT)
    if tray:
        p.box(1.5, height, 1, width - 2.5, height + 2.2, 6, M.KITCHEN_CAB_TOP)
    return p


def hood(width=16, height=27.6):
    p = Prop("range_hood", sound="metal", label="Range Hood")
    p.box(0, 1, 0.8, width, height, 8.8, M.KITCHEN_CAB_BODY, up=M.KITCHEN_CAB_TOP)
    p.box(0, 0, 0, width, 1.2, 8.8, M.KITCHEN_CAB_FRONT, up=M.KITCHEN_CAB_TOP)
    p.box(1, -0.05, 1, width - 1, 0, 7.8, M.SLOT)
    for x in (width - 3.4, width - 2.0):
        p.box(x, 1.7, 0.6, x + 1, 2.7, 0.8, M.SLOT)
    return p


def cooktop():
    p = Prop("cooktop", collide=False, sound="metal", label="Cooktop")
    p.box(1, 0, 2, 15, 0.3, 11, M.BLACK)
    for x, z in ((4, 4.5), (11, 4.5), (4, 8.5), (11, 8.5)):
        p.box(x - 1.3, 0.3, z - 1.3, x + 1.3, 0.4, z + 1.3, M.DARK)
    # frying pan with a handle pointing at the room
    p.box(8.6, 0.4, 2.6, 13.4, 1.4, 7.0, M.DARK, up=M.BLACK)
    p.box(10.5, 0.9, 0.2, 11.5, 1.3, 2.6, M.DARK)
    return p


def counter_shelf():
    """Open wooden shelf unit standing on the counter at the north end (y=0 is the counter top)."""
    p = Prop("counter_shelf", label="Counter Shelf")
    for x in (0, 12):
        for z in (0, 8):
            p.box(x, 0, z, x + 1, 11.6, z + 1, M.WOOD_DK)
    for y in (5.2, 10.2):
        p.box(0, y, 0, 13, y + 1, 9, M.WOOD, down=M.WOOD_DK)
    p.box(2, 6.2, 2, 5.5, 9.6, 6, M.WHITE)
    p.box(7, 6.2, 2.5, 11.5, 7.6, 6.5, M.WHITE2)
    p.box(7.6, 7.6, 3.1, 10.9, 8.4, 5.9, M.WHITE)
    p.box(3, 11.2, 2, 9, 12.4, 6, M.OFFWHITE)
    return p


def dish_stack():
    p = Prop("dish_stack", collide=False, sound="stone", label="Dishes")
    p.box(1, 0, 1, 6, 0.8, 6, M.WHITE2)
    p.box(1.4, 0.8, 1.4, 5.6, 1.6, 5.6, M.WHITE)
    p.box(1.8, 1.6, 1.8, 5.2, 2.4, 5.2, M.WHITE2)
    p.box(7.5, 0, 2, 10.5, 3.2, 5, M.WHITE)
    p.box(8.0, 3.2, 2.5, 10.0, 6.0, 4.5, M.WHITE2)
    p.box(11.5, 0, 0.5, 14.5, 4.4, 3.5, M.OFFWHITE)
    return p


def pendant_lamp(drop=8.0):
    """Dark dome lamp hanging `drop` px below the ceiling (y=0 is the dome's rim)."""
    p = Prop("pendant_lamp", collide=False, sound="metal", label="Pendant Lamp")
    shade = Solid("#2b2d30")
    for i, (r, h0, h1) in enumerate(((5.2, 0, 1.4), (4.6, 1.4, 2.8), (3.6, 2.8, 4.2), (2.3, 4.2, 5.4), (1.0, 5.4, 6.4))):
        b = r * 0.45
        p.box(8 - r, h0, 8 - b, 8 + r, h1, 8 + b, shade)
        p.box(8 - b, h0, 8 - r, 8 + b, h1, 8 + r, shade)
        p.box(8 - r * 0.72, h0, 8 - r * 0.72, 8 + r * 0.72, h1, 8 + r * 0.72, shade)
    p.box(7.75, 6.4, 7.75, 8.25, 6.4 + drop, 8.25, M.BLACK)
    p.box(7.2, 0.2, 7.2, 8.8, 1.6, 8.8, Solid("#fff2c8"), shade=False)
    return p


# --------------------------------------------------------------------------- sofa and textiles

def sofa(width=39, arm=3.5, arm_depth=12):
    """Brown sofa: seat 10 high and 14 deep across the full width, back 19 high, short arms 18 high
    that stop `arm_depth` px in front of the rear face. Front toward -z."""
    p = Prop("sofa", sound="wool", label="Sofa")
    p.box(0, 0, 18 - arm_depth, arm, 18, 18, M.SOFA, up=M.SOFA_DARK)
    p.box(width - arm, 0, 18 - arm_depth, width, 18, 18, M.SOFA, up=M.SOFA_DARK)
    p.box(0, 0, 0.3, width, 10, 14, M.SOFA_LIGHT, north=M.SOFA, east=M.SOFA, west=M.SOFA)
    p.box(arm, 0, 14, width - arm, 19.3, 18, M.SOFA, up=M.SOFA_DARK)
    p.box(width / 2 - 0.15, 9.6, 0.3, width / 2 + 0.15, 10.02, 14, M.SOFA_DARK)
    return p


def sofa_support(x, z, width=39, arm=3.5, arm_depth=12):
    """Height of the sofa surface under local point (x along the width, z from the front)."""
    if not (0 <= x < width and 0.3 <= z < 18):
        return 0.0
    if z >= 18 - arm_depth and (x < arm or x >= width - arm):
        return 18.0
    if z >= 14:
        return 19.3
    return 10.0


def bump(nx, nz, peaks, floor=0.0):
    """Smooth height map: max of elliptical bumps (cx, cz, rx, rz, height, sharpness)."""
    jj, ii = np.mgrid[0:nz, 0:nx]
    h = np.full((nz, nx), floor, dtype=float)
    for cx, cz, rx, rz, height, k in peaks:
        d = ((ii + 0.5 - cx) / rx) ** 2 + ((jj + 0.5 - cz) / rz) ** 2
        h = np.maximum(h, height * np.clip(1 - d ** k, 0, 1))
    return np.rint(h).astype(int)


def draped_heap(name, nx, nz, peaks, support):
    """Blanket pile draped over furniture: cloth only where the bump surface rises above `support`
    (an nz x nx array of heights)."""
    p = Prop(name, collide=False, sound="wool", label="Blanket Heap")
    return mound(p, 0, 0, 0, bump(nx, nz, peaks), M.HEAP, support=np.ceil(support).astype(int))


def seat_heap(nx, nz, peaks, name):
    p = Prop(name, collide=False, sound="wool", label="Blanket")
    return mound(p, 0, 0, 0, bump(nx, nz, peaks), M.HEAP)


def throw_blanket():
    """Blue knitted throw over the sofa back (y=0 is 5 px below the back's top). x runs along the back."""
    p = Prop("blue_throw", collide=False, sound="wool", label="Blue Throw")
    rng = np.random.default_rng(21)
    pal = np.array([(44, 80, 156), (58, 104, 184), (86, 164, 214), (36, 62, 128), (102, 188, 226)], dtype=float)
    arr = pal[rng.integers(len(pal), size=(16, 16))].astype(np.uint8)
    knit = Tile(Image.fromarray(arr, "RGB"))
    p.box(0, 5, -0.8, 7, 6.4, 5.0, knit)  # over the top
    p.box(0.5, 0, -0.8, 6.5, 5, 0, knit)  # front flap
    p.box(0, -1, 4.2, 7, 5, 5.0, knit)  # back flap
    return p


def rug(nx=28, nz=44):
    """Yellow rug with an olive meander border (x is the short side)."""
    p = Prop("rug_yellow", collide=False, sound="wool", label="Yellow Rug")
    field, field2 = (236, 180, 28), (226, 168, 20)
    edge, key, line = (112, 92, 22), (218, 172, 40), (176, 122, 26)
    arr = np.zeros((nz, nx, 3), dtype=np.uint8)
    for j in range(nz):
        for i in range(nx):
            d = min(i, j, nx - 1 - i, nz - 1 - j)
            if d < 3:
                c = key if (d == 1 and ((i + j) // 2) % 2 == 0) else edge
            elif d == 3:
                c = line
            else:
                c = field if (i + j) % 2 else field2
            arr[j, i] = c
    p.box(0, 0, 0, nx, 0.5, nz, Solid(edge), up=Img(Image.fromarray(arr, "RGB")))
    return p


# --------------------------------------------------------------------------- window wall

def blinds(length, height):
    p = Prop("blinds", collide=False, label="Wooden Blinds")
    p.box(0, 0, 0, length, height, 0.16, M.BLIND_GAP)
    count = max(1, int(round(height / 3.5)))
    pitch = height / count
    slat_height = min(2.1, pitch * 0.6)
    for i in range(count):
        y0 = i * pitch
        y1 = min(height, y0 + slat_height)
        face = M.BLIND_SLAT if i % 3 else M.BLIND_SLAT_ALT
        p.box(0, y0, 0.1, length, y1, 0.5, face,
              up=M.BLIND_SLAT_HIGHLIGHT, down=M.BLIND_SLAT_UNDERSIDE,
              north=M.BLIND_GAP, south=face)
    return p


def header(length):
    p = Prop("blinds_header", label="Blinds Header")
    p.box(0, 0, 0, length, 4, 2.5, M.HEADER)
    return p


# --------------------------------------------------------------------------- TV wall

def tv_stand():
    """White two-tier media console, 38 wide and 6 deep. Local x grows to the viewer's left."""
    p = Prop("tv_stand", label="TV Stand")
    body, front, top = M.TV_STAND_BODY, M.TV_STAND_FRONT, M.TV_STAND_TOP
    p.box(0, 5.9, 0, 38, 8.15, 6, body, up=top, north=front, south=front)  # lower shelf
    p.box(1.9, 2.5, 0.5, 36.1, 3.8, 6, body, up=top, north=front, south=front)  # bottom board
    p.box(0, 0, 0, 1.9, 5.9, 6, body, up=top, north=front, south=front)
    p.box(36.1, 0, 0, 38, 5.9, 6, body, up=top, north=front, south=front)
    p.box(22.3, 8.15, 1, 24.2, 12.55, 5, body, up=top, north=front, south=front)  # the visible support
    p.box(13.8, 8.15, 1, 15.7, 12.55, 5, body, up=top, north=front, south=front)
    p.box(10.5, 12.55, 0, 27.5, 13.8, 6, body, up=top, north=front, south=front)  # top shelf
    return p


def tv_items():
    """Things on the console, in the console's local frame (same placement as tv_stand)."""
    p = Prop("tv_items", collide=False, label="Console Clutter")
    # soundbar, small black cube
    p.box(14, 13.8, 0.6, 21.8, 15.0, 2.0, M.BLACK)
    p.box(11, 13.8, 1, 12.2, 15.2, 2.2, M.BLACK)
    # orange cube figurine
    o, o2, pk = Solid("#eb9a1e"), Solid("#f4b232"), Solid("#e0705a")
    p.box(22.8, 13.8, 1.2, 25.8, 14.8, 2.8, o)
    p.box(23.3, 14.8, 1.4, 24.3, 15.8, 2.6, pk)
    p.box(24.3, 14.8, 1.4, 25.3, 15.8, 2.6, o2)
    p.box(23.8, 15.8, 1.5, 24.8, 16.8, 2.5, o)
    p.box(24.0, 16.8, 1.6, 24.7, 17.5, 2.4, o2)
    # olive book lying flat, pages toward the viewer's right
    p.box(15.6, 8.15, 0.5, 22.3, 9.9, 4.5, Solid("#6f6d2c"))
    p.box(15.0, 8.35, 0.7, 15.6, 9.7, 4.3, Solid("#b9b39a"))
    # lavender console and black gamepad on the bottom board
    lav, lav2 = Solid("#8e8399"), Solid("#a297ad")
    p.box(25, 3.8, 1, 29.9, 6.0, 4.5, lav)
    p.box(26, 6.0, 1.5, 28.9, 6.6, 4, lav2)
    p.box(26.6, 4.6, 0.8, 28.3, 5.4, 1.0, M.DARK)
    p.box(13.7, 3.8, 0.6, 23.7, 4.6, 3.0, M.BLACK)
    p.box(14.2, 4.6, 0.9, 16.6, 5.1, 2.7, M.DARK)
    p.box(20.8, 4.6, 0.9, 23.2, 5.1, 2.7, M.DARK)
    return p


def lava_lamp():
    p = Prop("lava_lamp", collide=False, sound="glass", label="Lava Lamp")
    base, base2 = Solid("#d6d4cc"), Solid("#c2c0b8")
    p.box(5.7, 0, 5.7, 10.3, 0.7, 10.3, base)
    p.box(6.1, 0.7, 6.1, 9.9, 1.4, 9.9, base2)
    body = Solid("#7a736d")
    rows = ["ggg", "grg", "ggg", "ggr", "ggg", "rgg", "rgg", "ggg", "ggg", "grr", "ggg"]
    art = pix(rows, {"g": "#7a736d", "r": "#b84a3c"})
    p.box(6.5, 1.4, 6.5, 9.5, 12.4, 9.5, body, north=art, south=art, east=art, west=art)
    p.box(6.8, 12.4, 6.8, 9.2, 13.0, 9.2, base2)
    return p


def tv():
    """24 x 16.5 flat TV on a foot (the picture is a separate emissive prop). y=0 is the shelf."""
    p = Prop("tv", sound="glass", label="Television")
    frame = Solid("#1b1c1e")
    p.box(0, 1.6, 2.5, 24, 18.1, 4, frame)
    p.box(11, 0, 2.8, 13, 1.6, 3.8, frame)
    p.box(8, 0, 1.5, 16, 0.3, 5, frame)
    return p


def tv_picture():
    """The glowing picture: murky olive scene with two yellow-green figures, like the frame."""
    w, h = 44, 30
    rng = np.random.default_rng(5)
    yy, xx = np.mgrid[0:h, 0:w]
    img = np.zeros((h, w, 3), dtype=float)
    img[:] = (58, 58, 40)
    img += rng.normal(0, 4, (h, w, 1))

    def blob(cx, cy, rx, ry, col, soft=1.0):
        d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
        a = np.clip(1.2 - d, 0, 1)[:, :, None] ** soft
        img[:] = img * (1 - a) + np.array(col, dtype=float) * a

    blob(13, 14, 7.5, 9, (150, 144, 62))
    blob(12, 9, 5.5, 4.5, (178, 170, 78))
    blob(15, 20, 8, 5, (128, 120, 52))
    blob(10, 8, 1.3, 1.3, (40, 38, 26))
    blob(15, 8, 1.3, 1.3, (40, 38, 26))
    blob(13, 13, 4, 1.0, (70, 60, 34))
    blob(40, 9, 5, 7, (160, 156, 80))
    blob(41, 8, 1.6, 1.6, (48, 46, 30))
    blob(30, 17, 1.0, 2.6, (214, 150, 84))
    img[22:25, 4:22] = img[22:25, 4:22] * 0.5 + np.array((120, 60, 40)) * 0.5
    art = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")
    p = Prop("tv_picture", collide=False, hidden=True, label="TV Picture")
    p.box(0, 0, 0, 22.8, 15.3, 0.1, Solid("#1b1c1e"), north=Img(art))
    return p


def plant():
    """Floor plant: terracotta pot with a ball of 2 px leaf cubes. Pot axis at x=z=8."""
    p = Prop("plant", collide=False, label="Potted Plant")
    pot, pot2, soil = Solid("#b4563a"), Solid("#a04a30"), Solid("#3a2a1e")
    p.box(4.5, 0, 4.5, 11.5, 2, 11.5, pot2)
    p.box(4, 2, 4, 12, 5.6, 12, pot)
    p.box(3.6, 5.6, 3.6, 12.4, 6.6, 12.4, pot2)
    p.box(4.4, 6.2, 4.4, 11.6, 6.7, 11.6, soil)
    p.box(7.4, 6.6, 7.4, 8.6, 13, 8.6, Solid("#5a4028"))
    return p


def plant_leaves():
    """Foliage as its own prop so the 2 px cubes can spill over neighbouring cells."""
    p = Prop("plant_leaves", collide=False, label="Plant Leaves")
    rng = np.random.default_rng(42)
    greens = [Solid(c) for c in ("#3f6b56", "#33594b", "#4d7c60", "#2b4d42", "#5a8a66")]
    lime = [Solid("#8c9a3e"), Solid("#a2ac4a")]
    for gx in range(-4, 5):
        for gy in range(0, 9):
            for gz in range(-4, 5):
                d = (gx / 4.2) ** 2 + ((gy - 4) / 4.6) ** 2 + (gz / 4.2) ** 2
                if d > 1 or rng.random() > 0.42 + 0.3 * d:
                    continue
                col = lime[int(rng.integers(2))] if gy >= 7 and rng.random() < 0.6 else greens[int(rng.integers(5))]
                x, y, z = 8 + gx * 2 - 1, gy * 2, 8 + gz * 2 - 1
                p.box(x, y, z, x + 2, y + 2, z + 2, col)
    return p


def painting(name, rows, palette, frame="#6b4a2e", border=1.0):
    """Framed pixel-art picture, 1 px thick, hanging face toward -z. Size follows the art."""
    h, w = len(rows), len(rows[0])
    p = Prop(name, collide=False, label="Painting")
    fr = Solid(frame)
    p.box(0, 0, 0.4, w + 2 * border, h + 2 * border, 1.0, fr)
    p.box(border, border, 0.2, w + border, h + border, 0.4, fr, north=pix(rows, palette))
    return p


PAINT_PAL = {"t": "#b9966c", "b": "#7c5436", "d": "#4c3222", "c": "#2e8e9a", "p": "#c9a28c", "k": "#2a211a",
             "w": "#e6e2d6", "g": "#8f9aa0"}

BIG_PAINTING = [
    "ttbbttttccdbtt", "tbbbtttpccdbbt", "bbttttppccttbb", "bttppttbbccttb", "ttpppbbbdcctbb", "tbbpbbddbbcctt",
    "bbbbttdbbttccb", "dbbtttbbttpccd", "ddtttbbbtppbcc", "bttbbbdbbpbbcc", "ttbbddbbttbbtc", "tbbbdttttbbbtt",
    "bbttttppttbdbb", "bttbbtppbbdddb",
]
SMALL_PAINTING = ["ccpt", "cctt", "ccbp", "tccb", "tbcc", "ppcc"]
WALL_MASK = ["..wwww.", ".wwwwww", "wwkwwkw", "wwwwwww", "wgwwwgw", ".wwgww.", "..www.."]


def wall_mask():
    p = Prop("wall_mask", collide=False, label="Wall Ornament")
    w, g, k = Solid(PAINT_PAL["w"]), Solid(PAINT_PAL["g"]), Solid(PAINT_PAL["k"])
    for j, row in enumerate(WALL_MASK):
        for i, c in enumerate(row):
            if c != ".":
                y = len(WALL_MASK) - 1 - j
                p.box(i, y, 0, i + 1, y + 1, 1.0, {"w": w, "g": g, "k": k}[c])
    return p


def hall_rack():
    """Wooden frame with a yellow panel seen at the right edge of the doorway frame."""
    p = Prop("hall_rack", label="Hall Rack")
    p.box(0, 0, 0, 1.2, 42, 1.2, M.WOOD_DK)
    for y in (0, 12.5, 26, 39.5):
        p.box(0, y, 0, 9, y + 1.4, 1.2, M.WOOD_DK)
    p.box(1.2, 1.4, 0.6, 9, 42, 1.0, Solid("#e2aa1c"))
    return p
