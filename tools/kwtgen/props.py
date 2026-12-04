"""Prop library. Every function returns a Prop authored in model px with its front toward -z;
local +x is on the viewer's left when looking at the front. Sizes come from the frame metrology
described in docs/SCENE.md."""
import math
from pathlib import Path

import numpy as np
from PIL import Image

from . import mats as M
from .core import Img, Prop, Solid, Tile, mat_r, mat_s, mat_t

BUCKET_WHITE = Solid("#cfc6ae")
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

def bucket_filling(p, rim=7.85):
    # The crumb bed follows the inside of the octagon, so it can't poke through the lip.
    p.box(6.6, 2.18, 6.6, 9.4, rim-.5, 9.4, "#a14d0a")
    spans = (1.14, 1.68, 2.18, 2.56, 2.56, 2.56, 2.56, 2.18, 1.68, 1.14)
    for j, span in enumerate(spans):
        z = 8 + (j - 5) * 0.51
        p.box(8 - span, rim - 0.5, z, 8 + span, rim + 0.06, z + 0.51, "#ab530b", skip=("down",))

    # Each flake has its own yaw and tipped cross-section. Keep the folds on a common pivot.
    chips = (
        (2.02, 1.18, .81, 1.73, 1.25, 32, 34, 0), (.42, 1.57, 1.17, 1.68, 1.35, -14, 37, 1),
        (-1.18, 1.35, .80, 1.59, 1.42, 60, 29, 2), (-2.18, .08, .71, 1.50, 1.65, -37, 49, 0),
        (1.20, -.07, .73, 1.82, 1.28, -48, 24, 2), (-.45, .03, .78, 1.60, 1.62, 21, 43, 0),
        (2.01, -1.08, .51, 1.55, 1.62, -27, 28, 1), (.93, -1.42, .47, 1.63, 1.30, 57, 33, 0),
        (-.97, -1.14, .55, 1.93, 1.41, -55, 39, 2), (-1.86, -1.28, .47, 1.38, 1.44, 14, 31, 1),
        (.04, -2.15, .36, 1.71, 1.40, 41, 23, 2), (.18, -.85, .89, 1.53, 1.40, -21, 31, 1),
    )
    colours = (("#ffb32c", "#ee8809", "#ab4c07"), ("#ed9e2e", "#cf6a08", "#8b3d06"),
               ("#ff9b13", "#db7103", "#a94d01"))
    facets = []
    for i, (x, z, rise, w, d, turn, slope, colour) in enumerate(chips):
        light, amber, crust = colours[colour]
        chip = Prop(f"chip_{i}", collide=False, hidden=True, label="Folded Chip")
        # The clipped corners belong to the 3D flake, not a picture facing the camera.
        for z0, z1, left, right in ((-.48, -.33, -.24, .20), (-.33, -.15, -.38, .36),
                                                   (-.15, 0, -.50, .43), (0, .18, -.44, .50),
                                                   (.18, .35, -.31, .41), (.35, .52, -.12, .22)):
            top = light if z0 < 0 else amber
            rot = None if z0 < 0 else ("x", 22.5, (0, 0, 0))
            chip.box(left*w, -.115, z0*d, right*w, 0, z1*d, crust, up=top, rot=rot)
        m = mat_t(8 + x, rim + rise, 8 + z) @ mat_r("y", turn) @ mat_r("x", -slope)
        facets.append((chip, m))
    return facets


def _paper_panel(kind, base, radius, height, stripe):
    """One inclined face. Its cutout tapers the face sideways; the transform supplies the slope."""
    p = Prop("bucket_paper_" + kind, collide=False, hidden=True, label="Paper Panel")
    size = 128
    y, x = np.mgrid[:size, :size]
    u, v = (x + .5) / size, (y + .5) / size
    half = (1-v) + v*base/radius
    alpha = np.where(abs(2*u-1) <= half + .016, 255, 0).astype(np.uint8)
    white, red = np.array([159, 145, 125]), np.array([171, 42, 27])
    paper = np.broadcast_to(white, (size, size, 3)).copy()
    if stripe == "red":
        paper[v < .83] = red
    elif stripe == "tab":
        paper[:] = red
        paper[(v < .30) & (abs(u-.5) < .23)] = (213, 196, 166)
    elif stripe == "print":
        paper[(v > .82) & (v < .94) & (abs(u-.5) < .43)] = (32, 31, 24)
    # A light step beneath the lip and compression creases low on the stiff paper.
    tone = .87 + .14*(1-v) + .055*np.cos(np.pi*u)
    tone += .13 * ((v < .13) & (u > .14))
    tone -= .07 * ((u > .63-.19*v) & (v > .27))
    rgb = np.uint8(np.clip(paper*tone[:, :, None], 0, 255))
    outer = Img(Image.fromarray(np.dstack((rgb, alpha))))
    inner = Img(Image.fromarray(np.dstack((np.uint8(np.clip(paper*.67, 0, 255)), alpha))))
    w = radius*math.tan(math.pi/8) + .014
    p.box(-w, 0, -.008, w, math.hypot(height, radius-base), .008, north=outer, south=inner)
    return p


def bucket(name="bucket", *, filled=False, striped=False):
    """Hollow octagon assembled as sloping panels, a folded rim, a bottom and optional contents."""
    p = Prop(name, collide=False, sound="wool", label="Snack Bucket")
    base, radius, height = (2.0 if filled else 2.30), 2.81, 5.52
    rim, half = 3.04, 3.04*math.tan(math.pi/8) + .018
    for angle in (0, 45):
        rot = ("y", angle, (8, 7.24, 8)) if angle else None
        for x1, z1, x2, z2 in ((-half, -rim, half, -rim+.36), (-half, rim-.36, half, rim),
                                (-rim, -half, -rim+.36, half), (rim-.36, -half, rim, half)):
            p.box(8+x1, 7.24, 8+z1, 8+x2, 7.85, 8+z2, BUCKET_WHITE,
                  up="#eee0c4", down="#ad9e83", rot=rot, shade=False)
    for z, span in ((-1.85, 1.05), (-1.35, 1.50), (-.80, 1.89), (-.25, 1.94),
                    (.30, 1.89), (.85, 1.55), (1.40, 1.00)):
        p.box(8-span, 2.0, 8+z, 8+span, 2.18, 8+z+.55, "#b6aa8f", up="#8d806e")
    parts = [(p, mat_s(1))]
    slope = -math.degrees(math.atan2(radius-base, height))
    panels = {}
    for i in range(8):
        pattern = ("tab" if i % 2 else "red") if striped else ("red" if i % 2 else "white")
        if filled and i == 0:
            pattern = "print"
        if pattern not in panels:
            panels[pattern] = _paper_panel(name + "_" + pattern, base, radius, height, pattern)
        m = mat_t(8, 2, 8) @ mat_r("y", i*45) @ mat_t(0, 0, -base) @ mat_r("x", slope)
        parts.append((panels[pattern], m))
    if filled:
        parts.extend(bucket_filling(p))
    return parts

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
    p.box(7.6, 1.2, 4.52, 8.9, 4.2, 5.13, w)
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


def _cup(p, x, y, z, width, height, glaze):
    rim = .24
    p.box(x, y, z, x+width, y+height, z+width, glaze, up="#817f72")
    for a, b, c, d in ((0, 0, width, rim), (0, width-rim, width, width),
                       (0, rim, rim, width-rim), (width-rim, rim, width, width-rim)):
        p.box(x+a, y+height, z+b, x+c, y+height+.16, z+d, glaze)
    for dy in (.3, height-.85):
        p.box(x+width, y+dy, z+.65, x+width+.72, y+dy+.36, z+1.15, glaze)
    p.box(x+width+.44, y+.3, z+.65, x+width+.72, y+height-.49, z+1.15, glaze)


def fridge_rack(width=11.4):
    """Wooden two-level rack on top of the fridge with storage boxes (y=0 is the fridge top)."""
    p = Prop("fridge_rack", label="Storage Rack")
    for y in (3.3, 10.7):
        p.box(0, y, 0, 12, y + .75, width, M.WOOD, down=M.WOOD_DK)
    # The front is open: the slim uprights sit behind the cups, not across their silhouettes.
    for x, z in ((.3, width-1), (11.15, width-1), (.3, .35)):
        p.box(x, 0, z, x+.66, 11.6, z+.66, M.WOOD)
    for x, z, height in ((1.0, 1.25, 3.45), (4.15, 1.9, 4.15), (7.55, 1.9, 3.8),
                          (3.2, 6.0, 3.85), (7.0, 5.7, 4.15)):
        _cup(p, x, 4.05, z, 2.15, height, "#c3c8bb")
    for x in (1.2, 6.25):
        p.box(x, 11.45, 1.1, x+3.8, 13.7, 6.9, M.GREY, up=M.WHITE2)
        p.box(x-.10, 13.7, 1, x+3.9, 14.1, 7, M.OFFWHITE)
    return p


def base_cabinet(kind, width=11.5):
    p = Prop("cabinet_" + kind, label="Kitchen " + kind.title())
    p.box(0, 1.3, .5, width, 15, 9.25, M.CAB_DARK)
    p.box(.3, 0, 1.1, width-.3, 1.3, 9.25, M.CAB_DARK2)
    if kind == "oven":
        p.box(.16, 12.4, 0, width-.16, 14.7, .5, "#697479")
        p.box(.6, 13.0, -.05, width-.6, 14.05, 0, "#263036")
        p.box(.20, 1.6, 0, width-.20, 12, .5, M.CAB_DARK2)
        glass = pix(["ffffffffff", "lmmmmmmmml", "lmsmmmssml", "lmmssssmml", "llllmlllll"],
                    dict(f="#65747a", l="#384348", m="#46565b", s="#778488"))
        p.box(.9, 3.0, -.08, width-.9, 9.8, 0, M.METAL, north=glass)
        p.box(1.45, 10.0, -.45, width-1.45, 10.77, 0, "#abb0ad", down="#59646a")
    else:
        for y1, y2 in ((1.55, 5.6), (5.88, 10), (10.24, 14.8)):
            p.box(.18, y1, 0, width-.18, y2, .5, M.CAB_DARK)
            p.box(1.0, y2-2.08, -.08, width-1.0, y2-.95, 0, "#212c30", up="#354148")
    return p


def counter(length, depth=9.85):
    p = Prop("counter", label="Counter Top")
    p.box(0, 0, 0, length, .88, depth, M.COUNTER, down=M.WOOD_DK)
    p.box(0, .88, 0, length, 1, depth, "#c4b68f")
    return p


def coffee_rack():
    p = Prop("coffee_rack", collide=False, label="Coffee Station")
    wood, edge = "#b9a16c", "#927345"
    for x, z in ((0, 0), (8.7, 0), (.4, 5.8), (8.7, 5.8)):
        p.box(x, 0, z, x+.42, 10.2, z+.47, edge)
    for h in (4.25, 9.35):
        p.box(-.25, h, -.2, 9.35, h+.49, 6.35, wood, down=edge)
    _cup(p, 2.0, 4.74, 2.9, 1.75, 2.5, "#bfc2b9")
    for i, w in enumerate((2.6, 2.65, 2.45)):
        p.box(6.5-w/2, 4.74+i*.26, 3.1, 6.5+w/2, 4.95+i*.26, 5.8, M.WHITE2, up=M.WHITE)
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
    p.box(0, 0, 0, 10.2, .25, 8.2, "#333d3e")
    for x, z in ((2.4, 2.1), (7.5, 2.2), (2.4, 6), (7.5, 6)):
        p.box(x-1.45, .25, z-1.5, x+1.45, .38, z+1.5, M.DARK)
    p.box(4.7, .38, 1.4, 8.8, 1.16, 5.55, "#3a3d38", up="#1d2827")
    p.box(4.25, 1.16, 1.10, 9.25, 1.97, 5.85, "#404441", up="#292d26")
    p.box(6.1, 1.21, 5.8, 6.85, 1.64, 8.5, "#393e39")
    return p


def counter_shelf():
    """Open wooden shelf unit standing on the counter at the north end (y=0 is the counter top)."""
    p = Prop("counter_shelf", label="Counter Shelf")
    for x in (0, 12):
        for z in (0, 8):
            p.box(x, 0, z, x + 1, 11.6, z + 1, M.WOOD_DK)
    for y in (5.2, 10.2):
        p.box(0, y, 0, 13, y + 1, 9, M.WOOD, down=M.WOOD_DK)
    _cup(p, 1.5, 6.2, 1.5, 2.3, 3.1, "#c2c7ba")
    _cup(p, 5.2, 6.2, 3.3, 2.4, 3.25, "#acbec3")
    for i, width in enumerate((4.3, 4.65, 4.4)):
        p.box(9-width/2, 6.2+i*.48, 1.8, 9+width/2, 6.64+i*.48, 6.2, M.WHITE2, up=M.OFFWHITE)
    p.box(3, 11.2, 2, 8.6, 12.4, 6, M.OFFWHITE, down=M.GREY)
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


def bump(nx, nz, peaks, floor=0.0):
    """Smooth height map: max of elliptical bumps (cx, cz, rx, rz, height, sharpness)."""
    jj, ii = np.mgrid[0:nz, 0:nx]
    h = np.full((nz, nx), floor, dtype=float)
    for cx, cz, rx, rz, height, k in peaks:
        d = ((ii + 0.5 - cx) / rx) ** 2 + ((jj + 0.5 - cz) / rz) ** 2
        h = np.maximum(h, height * np.clip(1 - d ** k, 0, 1))
    return np.rint(h).astype(int)


def arm_throw():
    """Layered grey throw, drawn over the south arm in living-room coordinates."""
    p = Prop("blanket_heap", collide=False, sound="wool", label="Folded Throw")
    cloth = M.HEAP
    edge, light, shade = "#a99d85", "#d8ccae", "#978e7b"
    # Each tuple is an exposed tread and the free edge hanging below it.
    folds = ((37.2, 55.6, 44.0, 58.0, 3.7), (35.0, 54.7, 45.1, 57.2, 8.4),
             (33.0, 52.7, 46.0, 56.2, 11.1), (32.1, 50.4, 46.5, 54.0, 12.1),
             (32.7, 47.8, 46.3, 51.8, 12.9), (33.3, 45.1, 45.6, 49.3, 13.8))
    for x1, z1, x2, z2, top in folds:
        p.box(x1, .8, z1, x2, top, z2, cloth, up=light, east=edge)
        p.box(x1, top-.22, z2, x2, top, z2+.09, edge, south=light, up=light)
    for x, z, w, top in ((46.3, 41, 1.0, 12.7), (47.3, 42.2, .85, 11.8), (48.15, 44.3, .8, 10.3),
                          (48.95, 46.4, .65, 8.2), (45.4, 52.8, .9, 9.6)):
        p.box(x, 1.8, z, x+w, top, z+7, edge, east=shade, up=light)
    # On the cushion the same fabric bunches toward the near wrist.
    for i, zshift in enumerate((1.35, .65, -.05, -.35, .4, 1.1, 1.75)):
        x1 = 32.9 + 1.8*i
        for z, y in ((37.95, 10.8), (39.0, 11.6), (40.1, 12.5), (41.1, 13.3), (42.2, 14.15), (43.35, 14.9)):
            z1 = z + zshift
            if z1 < 46.3:
                p.box(x1, 9.94, z1, x1+1.8, y, 46.3, cloth, up=light, north=edge)
    p.box(33.8, 13.7, 44.0, 42.65, 14.95, 45.45, cloth, up=light, north=edge)
    # Narrow overlaps break the long vertical front face without turning it into a staircase.
    for x, z, w, low, high in ((33.7, 56.2, 6.8, 3.1, 10.4), (36.0, 57.3, 4.7, 1.2, 8.0),
                              (38.1, 58.0, 4.4, .8, 4.4), (40.8, 57.3, 1.1, .9, 7.3)):
        p.box(x, low, z, x+w, high, z+.2, edge, south=cloth, up=light)
    return p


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
    field, field2 = (229, 169, 37), (208, 148, 26)
    edge, key, line = (103, 74, 34), (187, 143, 57), (146, 89, 37)
    rng = np.random.default_rng(34)
    arr = np.zeros((nz, nx, 3), dtype=np.uint8)
    for j in range(nz):
        for i in range(nx):
            d = min(i, j, nx-1-i, nz-1-j)
            if d < 3:
                c = key if (d == 1 and ((i+j)//2) % 2 == 0) else edge
            elif d == 3:
                c = line
            else:
                c = field if (i//2 + j//2) % 2 else field2
            arr[j, i] = np.array(c) * rng.uniform(.89, 1.055)
    for x in range(1, nx-1, 3):
        p.box(x, .06, nz, x+1.55, .31, nz+.8, key if x % 2 else edge)
    p.box(0, 0, 0, nx, 0.5, nz, Solid(edge), up=Img(Image.fromarray(arr, "RGB")))
    return p


# --------------------------------------------------------------------------- window wall

def living_window():
    p = Prop("living_window", collide=False, label="Living Room Window")
    for x in (4.2, 8.2, 19.9, 48.8, 76.3):
        p.box(x, 5.7, -2.0, x+1.15, 48.5, -.64, "#8b999b", south="#a4ada7")
    for y in (6.1, 18.9, 31.5, 44.7):
        p.box(4.2, y, -2.35, 77.5, y+.77, -.91, "#818e8f", up="#afbab8")
    p.box(3.2, 4.9, -6, 78.0, 6.15, .10, "#7d8c87", up="#a3b3aa")
    return p


def night_view():
    p = Prop("living_courtyard", collide=False, label="Dusk Courtyard")
    sky = np.linspace((81, 105, 116), (53, 75, 85), 48).astype(np.uint8)[:, None, :]
    p.box(-16, 3, -35, 104, 67, -34.5, "#29393f", south=Img(Image.fromarray(sky)))
    for x, z, w, h in ((-12, -30, 26, 32), (15, -31.5, 23, 26), (37, -30, 31, 34), (70, -32, 29, 27)):
        p.box(x, 1, z, x+w, h, z+.7, "#435355", south="#475858")
        p.box(x-.4, h, z-.3, x+w+.4, h+1., z+1.2, "#5d6c69")
        for i in range(2, w-3, 7):
            for y in range(5, h-4, 7):
                p.box(x+i, y, z+.71, x+i+2.5, y+3, z+.76, "#33474a")
    return p


def blinds(length, height):
    p = Prop("blinds", collide=False, label="Wooden Blinds")
    # Slat centres repeat about every 2.32 model pixels on the rectified window plane.
    for i in range(20):
        y = .28 + i * 2.32
        if y + 1.1 > height:
            break
        face = M.BLIND_SLAT if i % 3 else M.BLIND_SLAT_ALT
        p.box(0, y, .05, length, y+.88, .56, face, up=M.BLIND_SLAT_HIGHLIGHT, down=M.BLIND_SLAT_UNDERSIDE)
        p.box(0, y+.88, .17, length, y+1.1, .57, M.BLIND_SLAT_HIGHLIGHT, down=face)
    for x in (10, 32, 57, 74):
        p.box(x, 0, .52, x+.32, height, .79, "#6b6355")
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
    p.box(11.2, 8.15, 2.9, 12.3, 12.55, 5.5, body, up=top, north=front, south=front)
    p.box(10.5, 12.55, 0, 27.5, 13.8, 6, body, up=top, north=front, south=front)  # top shelf
    return p


def console_glow():
    p = Prop("console_glow", hidden=True, collide=False, label="TV Reflection")
    upper = np.linspace((246, 231, 194), (255, 248, 225), 48).astype(np.uint8)[:, None, :]
    p.box(0, 0, 0, 17, .02, 6, up=Img(Image.fromarray(upper)), shade=False)
    p.box(0, -1.23, -.04, 17, 0, 0, north="#cabda4", shade=False)
    return p


def shelf_bounce():
    p = Prop("lower_shelf_bounce", hidden=True, collide=False, label="Console Shelf Bounce")
    z, x = np.mgrid[0:1:12j, 0:1:76j]
    shade = .75 + .19*np.exp(-((x-.71)/.32)**2) + .06*(1-z)
    top = Img(Image.fromarray(np.uint8(shade[:, :, None] * (194, 188, 168))))
    p.box(0, 0, 0, 19, .02, 6, up=top, shade=False)
    p.box(0, -1.65, -.04, 19, 0, 0, north="#8c8479", shade=False)
    return p


def tv_items():
    """Things on the console, in the console's local frame (same placement as tv_stand)."""
    p = Prop("tv_items", collide=False, label="Console Clutter")
    # soundbar, small black cube
    p.box(14, 13.8, 0.6, 21.8, 15.0, 2.0, M.BLACK)
    p.box(11, 13.8, 1, 12.2, 15.2, 2.2, M.BLACK)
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


def orange_figure():
    p = Prop("shelf_figurine", hidden=True, collide=False, label="Golden Figurine")
    amber, gold, rose = "#eb9a1e", "#ffc458", "#df7770"
    p.box(-1.32, 0, -.70, -.12, .85, .70, amber, up=gold)
    p.box(0, 0, -.70, 1.30, .85, .70, gold)
    p.box(-.56, .85, -.53, .49, 1.83, .50, amber)
    p.box(-.45, 1.83, -.51, .46, 2.54, .50, rose)
    p.box(-.47, 2.54, -.51, .47, 3.44, .50, gold)
    return p


def lava_lamp():
    p = Prop("lava_lamp", collide=False, sound="glass", label="Lava Lamp")
    base, base2 = Solid("#d6d4cc"), Solid("#c2c0b8")
    p.box(5.7, 0, 5.7, 10.3, 0.7, 10.3, base)
    p.box(6.1, 0.7, 6.1, 9.9, 1.4, 9.9, base2)
    body = Solid("#7a736d")
    rows = ["mmms", "mrms", "rrms", "mmms", "mmsl", "mslm", "srrm", "slmm", "msmm", "mrrl", "mmms"]
    art = pix(rows, {"m": "#827e74", "s": "#969387", "r": "#ad6555", "l": "#74776d"})
    p.box(6.65, 1.4, 6.65, 9.35, 12.4, 9.35, body, north=art, south=art, east=art, west=art)
    p.box(6.85, 12.4, 6.85, 9.15, 12.85, 9.15, base2)
    return p


def tv():
    """24 x 16.5 flat TV on a foot (the picture is a separate emissive prop). y=0 is the shelf."""
    p = Prop("tv", sound="glass", label="Television")
    frame = Solid("#1b1c1e")
    p.box(0, 2.2, 2.5, 25.0, 17.72, 4, frame)
    p.box(11.8, 0, 2.8, 13.8, 2.2, 3.8, frame)
    p.box(8, 0, 1.5, 16, 0.3, 5, frame)
    return p


def tv_picture():
    """Rectify only the film on the TV glass, not its bezel or anything in the room."""
    source = Path(__file__).resolve().parents[2] / "reference/frame2_tv_over_shoulder.png"
    with Image.open(source) as frame:
        panel = frame.convert("RGB").transform((192, 128), Image.Transform.QUAD,
                    (336, 146, 337, 433, 775, 430, 775, 169), resample=Image.Resampling.BICUBIC)
    art = panel.point(lambda v: min(255, round(1.65 * v)))
    p = Prop("tv_picture", collide=False, hidden=True, label="TV Picture")
    p.box(0, 0, 0, 24.8, 14.8, 0.1, Solid("#1b1c1e"), north=Img(art))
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
    """Open leaf clusters on branching stems, rather than a filled sphere."""
    p = Prop("plant_leaves", collide=False, label="Plant Leaves")
    palette = ("#315740", "#345d4b", "#3f7555", "#477e54", "#294b3c", "#63843d")
    rng = np.random.default_rng(42)
    for x, z, h in ((7.9, 8.1, 15), (5.7, 8.7, 10), (10.05, 7.3, 12), (7.0, 6.55, 11)):
        p.box(x-.30, -.5, z-.28, x+.31, h, z+.26, "#575630")
    for i in range(18):
        angle = i*2.39996
        y = 2.0 + i*.75
        r = 2.8 + 4.6*np.sin(np.pi*i/22)
        ux, uz = np.cos(angle), np.sin(angle)
        for j in range(1, 6):
            t = j/5
            x, z = 8 + ux*r*t, 8 + uz*r*t
            height = y + 1.85*np.sin(t*np.pi*.85)
            p.box(x-.30, height-.6, z-.28, x+.34, height+.3, z+.28, "#495638")
            if j < 2:
                continue
            side = (-1)**j
            dx, dz = -uz*side, ux*side
            x += .82*dx
            z += .82*dz
            w, d = .76 + .34*abs(dx), .75 + .39*abs(dz)
            material = palette[5] if i>15 and j>3 else palette[int(rng.integers(5))]
            p.box(x-w, height-.45, z-d, x+w, height+.55, z+d, material)
            p.box(x-.37+dx*.9, height+.2, z-.37+dz*.9,
                  x+.42+dx*.9, height+.96, z+.42+dz*.9, material)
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
    """Framed yellow textile just beyond the doorway, local origin at the bottom left."""
    p = Prop("hall_rack", label="Hall Rack")
    p.box(0, 0, 0, 8.75, .64, 1.05, "#886c43", south="#8e7143")
    p.box(0, .64, 0, .82, 41, .96, "#866a3f", east="#684b30")
    for k in range(16):
        bottom = .68 + k*2.50
        p.box(.04, bottom, .97, .82, bottom+.54, 1.055, "#4d402b")
    return p


def hall_textile():
    p = Prop("hall_textile", hidden=True, collide=False, label="Yellow Hall Textile")
    pattern = ("aaabaaba", "aabbaabb", "aabaaaba", "aaabaaca", "babbaaaa", "baabaaaa",
               "aaabbaba", "aabaadaa", "abaacaaa", "aaabaaaa", "abaaaaba", "babbaabb")
    yellow = pix(pattern, dict(a="#ffb600", b="#d89900", c="#ab3405", d="#615727"))
    p.box(.82, .63, .08, 8.75, 30.5, .82, "#e7a500", south=yellow)
    p.box(.82, .64, .83, 8.7, .80, .86, "#ba8021")
    return p
