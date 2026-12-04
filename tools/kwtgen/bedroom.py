"""Frame 1, looking north across the bedroom. Local coordinates start at the hall's east side."""
import numpy as np
from PIL import Image

from . import mats as M
from . import bedroom_clutter, workstation
from .bedroom_actor import stand
from .core import Img, Prop, mat_s, mat_t, noise

OX, OZ = 112, 96
WEST, EAST, NORTH, SOUTH, CEILING = -14.5, 93.6, -16, 76, 59.5
DOOR_N, DOOR_S, DOOR_H = 44, 60, 32


def floorboards():
    # The large furniture casts broad contact shadows, finer than Minecraft's light grid.
    rng = np.random.default_rng(42)
    z, x = np.meshgrid(np.linspace(NORTH - 2, SOUTH + 2, 384),
                       np.linspace(WEST - 2, EAST + 2, 448), indexing="ij")
    board = np.floor((z - NORTH + 2) / 3.2).astype(int)
    t = (z - NORTH + 2) % 3.2
    seams = (t < 0.38) | ((x + rng.uniform(0, 35, board.max() + 1)[board]) % 35 < 0.22)
    shade = rng.uniform(0.86, 1.13, board.max() + 1)[board] * np.where(seams, 0.52, 1.0)
    shade *= rng.uniform(0.97, 1.03, z.shape)
    chair = np.exp(-((x - 76) / 16)**2 - ((z - 1) / 13)**2)
    heap = np.exp(-((x - 13) / 15)**2 - ((z - 4) / 15)**2)
    rgb = shade[:, :, None] * (np.array([87, 64, 39]) - chair[:, :, None] * [49, 28, 14]
                               - heap[:, :, None] * [19, 13, 8])
    return Img(Image.fromarray(rgb.astype(np.uint8)))


def plaster_face(x1, y1, x2, y2):
    y, x = np.mgrid[y2:y1:32j, x1:x2:64j]
    bounce = np.exp(-((x + 1) / 48)**2 - ((y - 27) / 32)**2)
    rgb = np.array([75, 82, 72]) + bounce[:, :, None] * [90, 88, 54]
    return Img(Image.fromarray(rgb.astype(np.uint8)))


def shell():
    plaster = noise("#8a8867", amp=0.025, seed=40)
    cool = noise("#526653", amp=0.025, seed=41)
    walls = Prop("bedroom_wall", solid=True, sound="stone", label="Bedroom Plaster")
    for z1, y1, z2 in ((NORTH, 0, DOOR_N), (DOOR_N, DOOR_H, DOOR_S), (DOOR_S, 0, SOUTH)):
        walls.box(WEST - 2, y1, z1, WEST, CEILING, z2, plaster)
    walls.box(EAST, 0, NORTH, EAST + 2, CEILING, SOUTH, cool)
    walls.box(WEST, 0, SOUTH, EAST, CEILING, SOUTH + 2, plaster)
    # The curtains sit in front of an actual opening, not a printed window.
    for x1, y1, x2, y2 in ((WEST, 0, 11, CEILING), (77, 0, EAST, CEILING),
                           (11, 0, 77, 25.4), (11, 49, 77, CEILING)):
        walls.box(x1, y1, NORTH - 2, x2, y2, NORTH, plaster, south=plaster_face(x1, y1, x2, y2))

    floor = Prop("bedroom_floor", solid=True, label="Bedroom Floorboards")
    floor.box(WEST - 2, -16, NORTH - 2, EAST + 2, 0, SOUTH + 2, "#513b26", up=floorboards())
    ceiling = Prop("bedroom_ceiling", solid=True, label="Bedroom Slat Ceiling")
    ceiling.box(WEST - 2, CEILING, NORTH - 2, EAST + 2, CEILING + 4, SOUTH + 2,
                M.floor_stripes("#a9883d", "#49391b", 4, along="z", light_frac=0.72, vary=0.08))
    beam = Prop("bedroom_beam", label="Bedroom Ceiling Beam")
    beam.box(WEST, 56.2, NORTH, EAST, CEILING, NORTH + 2, "#403319")
    return walls, floor, ceiling, beam


def window():
    rail = Prop("curtain_rail", label="Curtain Cornice")
    face = np.linspace((230, 223, 146), (125, 156, 112), 48).astype(np.uint8)[None, :, :]
    rail.box(1.3, 51.75, -14.8, 85.6, 53.5, -12, "#ab9c77", south=Img(Image.fromarray(face)), down="#8b8063")
    rail.box(2.4, 51.05, -14.8, 84.6, 51.75, -12.8, "#837c5b")
    trim = Prop("bedroom_window", label="Window Frame")
    trim.box(10, 47.9, -16.2, 78, 51.3, -14.9, "#58644b")
    trim.box(11, 44, -16.1, 77, 47.9, -15.0, "#627a5d")
    for x in (11, 76, 43.4):
        trim.box(x, 25.4, -16.6, x + 1, 44, -15.3, "#46565c")
    trim.box(10, 25.4, -16.6, 78, 26.3, -14.7, "#596a70")
    trim.box(10, 24.7, -15.5, 78, 25.4, -14.5, "#88988e")

    cloth = Prop("bedroom_curtain", sound="wool", label="Midnight Curtains")
    for start, end, count in ((2.8, 22.1, 5), (66.7, 85.0, 5)):
        pitch = (end - start) / count
        cloth.box(start, 5.2, -14.3, end, 51.4, -13.75, "#1e2936")
        for i in range(count):
            x = start + i * pitch
            hem = 4.8 + 0.4 * (i % 2)
            cloth.box(x + 0.14 * pitch, hem, -13.75, x + 0.81 * pitch, 51.45, -13.15, "#25344b")
            cloth.box(x + 0.27 * pitch, hem, -13.15, x + 0.60 * pitch, 51.45, -12.85, "#28384e")
    radiator = Prop("bedroom_radiator", sound="metal", label="Radiator")
    radiator.box(17, 5.5, -16, 72, 23.8, -15.0, "#9daea2")
    for x in np.arange(17.4, 71, 1.65):
        radiator.box(x, 6.1, -15.0, x + 1.1, 23.5, -14.5, "#b3c4b6")
    return rail, trim, cloth, radiator


def winter_view():
    """Layers of snow-capped spruce boughs beyond the sill, with a dusk sky behind."""
    sky = Prop("winter_sky", collide=False, label="Dusk Sky")
    gradient = np.linspace((105, 146, 133), (65, 98, 86), 32).astype(np.uint8)[:, None, :]
    sky.box(-20, 8, -51, 109, 68, -50.5, "#455358", south=Img(Image.fromarray(gradient)))
    trees = Prop("winter_spruces", collide=False, label="Snowy Spruces")
    needles = noise("#586f67", amp=0.20, seed=43, size=32)
    snow = noise("#adbcac", amp=0.13, seed=44, size=32)
    rng = np.random.default_rng(45)
    iy, ix = np.mgrid[:12, :24]
    frost = iy + rng.uniform(-1, 1, iy.shape) < 2.2 + 1.7 * np.cos(ix / 2.6)
    bough = np.where(frost[:, :, None], [180, 199, 179], [93, 110, 100]) * rng.uniform(0.85, 1.15, (*iy.shape, 1))
    snowy_face = Img(Image.fromarray(bough.astype(np.uint8)))
    for x, z, h, r in ((8, -41, 51, 9), (22, -35, 48, 8), (38, -42, 50, 9),
                        (55, -37, 51, 8), (63, -35, 46, 7), (77, -43, 54, 9), (89, -35, 50, 8)):
        for i in range(7):
            radius = r * (i + 1) / 7
            y = h - i * 3.4
            for dx, dz, dy in ((radius, radius * 0.52, 0), (radius * 0.58, radius, 0.25)):
                trees.box(x - dx, y - 4.1 + dy, z - dz, x + dx, y + dy, z + dz, needles,
                          up=snow, south=snowy_face, east=snowy_face)
            trees.box(x - radius * 0.72, y - 1, z + radius * 0.42,
                      x + radius * 0.5, y + 0.2, z + radius * 0.60, snow)
    return sky, trees


def place(scene):
    for prop in (*shell(), *window(), *winter_view()):
        scene.place(prop, OX, 0, OZ, anchor="origin")
    # Keep the translucent pane out of the opaque frame's block render layer.
    pane = Prop("window_glass", layer="translucent", collide=False, hidden=True, label="Window Glass")
    pane.box(0, 0, 0, 16, 16, 0.1, south=(71, 92, 82, 36), north=(71, 92, 82, 36))
    scene.display(pane, mat_t(OX + 11, 25.4, OZ - 16.8) @ mat_s(66 / 16, 23.6 / 16, 1), bright=(11, 4))
    lamp = Prop("bedroom_fixture", label="Bedroom Ceiling Light")
    lamp.box(23, 57.1, -7.2, 39, CEILING, 1.6, "#3c3c32")
    lamp.box(25.5, 56.5, -6.2, 37, 57.1, 0.6, "#4a493d")
    scene.place(lamp, OX, 0, OZ, anchor="origin")
    bulb = Prop("bedroom_bulb", hidden=True, collide=False, label="Warm Bulb")
    bulb.box(0, 0, 0, 2.6, 0.25, 1.7, "#ffefaa", shade=False)
    scene.display(bulb, mat_t(OX + 29.9, 56.25, OZ - 2.9), bright=True)
    bedroom_clutter.place(scene, OX, OZ)
    workstation.place(scene, OX, OZ)
    stand(scene, OX, OZ)
    scene.light(OX + 21, 31, OZ + 24, 9)
    scene.light(OX + 76, 27, OZ + 4, 8)


def camera(scene):
    scene.camera("frame1", (OX + 48, 22, OZ + 58), 182.34, -1.10, roll=0.8, f=650, size=(1279, 725),
                 gamma=0.0, pre=["function kwt:pose/stand"], key=(-0.55, 0.75, 0.62), fill=(0.1, 0.25, -0.12))
