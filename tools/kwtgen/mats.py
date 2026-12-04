"""Shared materials. Colours are albedo estimates: the frames are graded very dark, so values were
back-solved from sampled regions (tools/sample_colors.py) assuming the fridge and stand are white."""
import numpy as np
from PIL import Image

from .core import Img, Solid, Tile, noise, rgb

# The scene is authored with x east / z south, then turned clockwise by this many quarter turns
# when it is placed in the world (see layout.py). World-locked tiles must account for it.
SCENE_TURNS = 1


def boards(base, seam, n=7, along="x", seed=3, vary=0.07):
    """Floor boards, n per block, running along the given *scene* axis on up/down faces."""
    rng = np.random.default_rng(seed)
    t = 16 * n
    arr = np.zeros((t, 64, 3), dtype=float)
    base = np.array(rgb(base), dtype=float)
    seam = np.array(rgb(seam), dtype=float)
    for i in range(n):
        y, x = np.mgrid[0:16, 0:64]
        drift = rng.uniform(0, 2 * np.pi)
        grain = (1 + rng.uniform(-vary, vary) + .085*np.cos(x*np.pi/32 + drift)
                 + .045*np.sin(y*1.7 + .65*np.cos(x*np.pi/16 + drift)))
        arr[i * 16:(i + 1) * 16] = base * grain[:, :, None]
        arr[i * 16:i * 16 + 2] = seam
        j = int(rng.integers(4, 60))  # one butt joint per board
        arr[i * 16:(i + 1) * 16, j:j + 1] = seam
    arr *= 1 + rng.uniform(-0.025, 0.025, (t, 64, 1))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    if (along == "z") != (SCENE_TURNS % 2 == 1):
        img = img.transpose(Image.TRANSPOSE)
    return Tile(img)


def stripes(light, dark, n, light_frac=0.6, horizontal=True, vary=0.0, seed=0, alpha_gap=False):
    """n light slats per block separated by dark gaps. On wall faces horizontal=True gives level
    slats; on floor/ceiling faces it means slats running along scene x."""
    rng = np.random.default_rng(seed)
    t = 16 * n
    arr = np.zeros((t, 16, 4), dtype=np.uint8)
    arr[:, :, :3] = rgb(dark)
    arr[:, :, 3] = 0 if alpha_gap else 255
    for i in range(n):
        tone = np.clip(np.array(rgb(light)) * (1 + rng.uniform(-vary, vary)), 0, 255)
        arr[i * 16:i * 16 + int(16 * light_frac), :, :3] = tone
        arr[i * 16:i * 16 + int(16 * light_frac), :, 3] = 255
    img = Image.fromarray(arr, "RGBA")
    if not horizontal:
        img = img.transpose(Image.TRANSPOSE)
    return Tile(img)


def floor_stripes(light, dark, n, along="z", **kw):
    """Slatted ceiling/floor texture with slats running along the given scene axis."""
    return stripes(light, dark, n, horizontal=(along == "x") != (SCENE_TURNS % 2 == 1), **kw)


def glazed_tiles():
    # Four-by-four glazed squares per block, with a bevel and independently mottled centres.
    rng = np.random.default_rng(17)
    a = np.empty((64, 64, 3))
    y, x = np.mgrid[:16, :16]
    for j in range(4):
        for i in range(4):
            glaze = np.array((133, 156, 166)) * rng.uniform(.70, 1.18)
            reflected = .84 + .20 * np.exp(-((x-5)/7)**2 - ((y-4)/9)**2)
            face = glaze * reflected[:, :, None] * rng.uniform(.98, 1.02, (16, 16, 1))
            face[:2] = glaze * 1.15
            face[:, :2] = glaze * 1.10
            face[-2:] = glaze * .74
            face[:, -1] = glaze * .73
            face[0] = face[:, 0] = (119, 143, 153)
            a[16*j:16*j+16, 16*i:16*i+16] = face
    return Tile(Image.fromarray(np.uint8(np.clip(a, 0, 255))))


def enamel(colour, brushed=False):
    y, x = np.mgrid[0:1:32j, 0:1:20j]
    edge = np.minimum.reduce((x, 1-x, y, 1-y))
    value = .94 + .07*np.sin(np.pi*x) + .06*(1-y) - .035*(edge < .034)
    if brushed:
        value += .065*np.exp(-((x-.82)/.14)**2) + .016*np.sin(32*x)
    return Img(Image.fromarray(np.uint8(np.clip(value[:, :, None] * rgb(colour), 0, 255))))


# Living-room shell only; the bedroom authors its own plaster materials.
WALL = noise("#515b4d", amp=0.02, seed=1)
FLOOR = boards("#a7804c", "#4a3324", n=7, along="x")
CEILING = floor_stripes("#a37a50", "#3a2718", n=6, along="z", light_frac=0.62, vary=0.05, seed=2)
BEAM = noise("#5a3d27", amp=0.05, seed=4)
KITCHEN_FLOOR = boards("#b5b7a3", "#737767", n=3, along="z", seed=5, vary=.06)
FRIDGE_BODY = enamel("#d5edf3", brushed=True)
FRIDGE_DOOR = enamel("#e7f4f7")
FRIDGE_TRIM = Solid("#949d99")
BLIND_SLAT = Solid("#826747")
BLIND_SLAT_ALT = Solid("#796348")
BLIND_SLAT_HIGHLIGHT = Solid("#a38462")
BLIND_SLAT_UNDERSIDE = Solid("#574938")
KITCHEN_CAB_BODY = Solid("#565e56")
KITCHEN_CAB_FRONT = enamel("#555f5c")
KITCHEN_CAB_TOP = Solid("#798177")
TV_STAND_BODY = Solid("#d8d6cb")
TV_STAND_FRONT = Solid("#e6e3d7")
TV_STAND_TOP = Solid("#fff5df")
HEADER = Solid("#514b3a")
WHITE = Solid("#e2e3e0")
WHITE2 = Solid("#d2d3d0")
OFFWHITE = Solid("#c4c5c2")
GREY = Solid("#9c9e9c")
CAB_DARK = enamel("#515f65")
CAB_DARK2 = Solid("#38434b")
CAB_HANDLE = Solid("#6a777a")
CAB_LIGHT = Solid("#b0b2b0")
CAB_LIGHT2 = Solid("#c0c2c0")
SLOT = Solid("#35373a")
COUNTER = Solid("#b99262")
WOOD = Solid("#b8915e")
WOOD_DK = Solid("#8f6c42")
BACKSPLASH = glazed_tiles()
SOFA = Solid("#74492f")
SOFA_DARK = Solid("#35281c")
SOFA_LIGHT = Solid("#83553a")
HEAP = noise("#cfc8b8", amp=0.045, seed=8)
BLACK = Solid("#161617")
DARK = Solid("#26272a")
METAL = Solid("#5c5e62")
