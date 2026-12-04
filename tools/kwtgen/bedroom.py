"""Frame 1, looking north across the bedroom. Local coordinates start at the hall's east side."""
import numpy as np
from PIL import Image

from . import mats as M
from .core import Img, Prop, Solid, noise

OX, OZ = 112, 96
WEST, EAST, NORTH, SOUTH, CEILING = -14.5, 93.6, -16, 76, 59.5


def shell():
    plaster = noise("#77766d", amp=0.025, seed=40)
    cool = noise("#637682", amp=0.025, seed=41)
    walls = Prop("bedroom_wall", solid=True, sound="stone", label="Bedroom Plaster")
    walls.box(WEST - 2, 0, NORTH, WEST, CEILING, SOUTH, plaster)
    walls.box(EAST, 0, NORTH, EAST + 2, CEILING, SOUTH, cool)
    walls.box(WEST, 0, SOUTH, EAST, CEILING, SOUTH + 2, plaster)
    # The curtains sit in front of an actual opening, not a printed window.
    for x1, y1, x2, y2 in ((WEST, 0, 11, CEILING), (77, 0, EAST, CEILING),
                           (11, 0, 77, 25.4), (11, 49, 77, CEILING)):
        walls.box(x1, y1, NORTH - 2, x2, y2, NORTH, plaster)

    floor = Prop("bedroom_floor", solid=True, label="Bedroom Floorboards")
    floor.box(WEST - 2, -16, NORTH - 2, EAST + 2, 0, SOUTH + 2,
              M.boards("#835e3e", "#382c21", n=5, along="x", seed=42, vary=0.12))
    ceiling = Prop("bedroom_ceiling", solid=True, label="Bedroom Slat Ceiling")
    ceiling.box(WEST - 2, CEILING, NORTH - 2, EAST + 2, CEILING + 4, SOUTH + 2,
                M.floor_stripes("#93734e", "#352c20", 4, along="z", light_frac=0.68, vary=0.08))
    beam = Prop("bedroom_beam", label="Bedroom Ceiling Beam")
    beam.box(WEST, 56.2, NORTH, EAST, CEILING, NORTH + 2, "#56412d")
    return walls, floor, ceiling, beam


def window():
    rail = Prop("curtain_rail", label="Curtain Cornice")
    rail.box(1.3, 51.75, -14.8, 85.6, 53.5, -12, "#b5aa91", down="#887c67")
    rail.box(2.4, 51.05, -14.8, 84.6, 51.75, -12.8, "#887e69")
    trim = Prop("bedroom_window", label="Window Frame")
    trim.box(10, 47.9, -16.2, 78, 51.3, -14.9, "#5c605a")
    trim.box(11, 44, -16.1, 77, 47.9, -15.0, "#888980")
    for x in (11, 76, 43.4):
        trim.box(x, 25.4, -16.6, x + 1, 44, -15.3, "#46565c")
    trim.box(10, 25.4, -16.6, 78, 26.3, -14.7, "#596a70")
    trim.box(10, 24.7, -15.5, 78, 25.4, -13.4, "#909b9e")

    cloth = Prop("bedroom_curtain", sound="wool", label="Midnight Curtains")
    for start, end, count in ((3.5, 22.9, 5), (66.0, 84.2, 5)):
        pitch = (end - start) / count
        cloth.box(start, 5.2, -14.3, end, 51.4, -13.75, "#25334a")
        for i in range(count):
            x = start + i * pitch
            hem = 4.8 + 0.4 * (i % 2)
            cloth.box(x + 0.14 * pitch, hem, -13.75, x + 0.81 * pitch, 51.45, -13.15, "#2a3952")
            cloth.box(x + 0.27 * pitch, hem, -13.15, x + 0.60 * pitch, 51.45, -12.85, "#2d3d57")
    radiator = Prop("bedroom_radiator", sound="metal", label="Radiator")
    radiator.box(17, 5.5, -15.5, 72, 23.8, -13.2, "#a7afb1")
    for x in np.arange(17.4, 71, 1.65):
        radiator.box(x, 6.1, -13.2, x + 1.1, 23.5, -12.7, "#bec4c3")
    return rail, trim, cloth, radiator


def winter_view():
    """Layers of snow-capped spruce boughs beyond the sill, with a dusk sky behind."""
    sky = Prop("winter_sky", collide=False, label="Dusk Sky")
    gradient = np.linspace((103, 130, 147), (64, 83, 88), 32).astype(np.uint8)[:, None, :]
    sky.box(-20, 8, -51, 109, 68, -50.5, "#455358", south=Img(Image.fromarray(gradient)))
    trees = Prop("winter_spruces", collide=False, label="Snowy Spruces")
    needles = noise("#42595c", amp=0.22, seed=43, size=32)
    snow = noise("#9cafb3", amp=0.13, seed=44, size=32)
    for x, z, h, r in ((8, -41, 51, 9), (22, -35, 48, 8), (38, -42, 50, 9),
                        (55, -37, 51, 8), (63, -35, 46, 7), (77, -43, 54, 9), (89, -35, 50, 8)):
        for i in range(7):
            radius = r * (i + 1) / 7
            y = h - i * 3.4
            for dx, dz in ((radius, radius * 0.52), (radius * 0.58, radius)):
                trees.box(x - dx, y - 4.1, z - dz, x + dx, y, z + dz, needles, up=snow)
            trees.box(x - radius * 0.72, y - 1, z + radius * 0.42,
                      x + radius * 0.5, y + 0.2, z + radius * 0.60, snow)
    return sky, trees


def place(scene):
    for prop in (*shell(), *window(), *winter_view()):
        scene.place(prop, OX, 0, OZ, anchor="origin")
    lamp = Prop("bedroom_fixture", label="Bedroom Ceiling Light")
    lamp.box(24, 56.5, -2, 36, CEILING, 4, "#444442")
    lamp.box(27.5, 56.3, -1.2, 30.5, 56.5, 2.8, "#e4bc7c", shade=False)
    scene.place(lamp, OX, 0, OZ, anchor="origin")
    scene.light(OX + 21, 31, OZ + 24, 9)
    scene.light(OX + 76, 27, OZ + 4, 8)


def camera(scene):
    scene.camera("frame1", (OX + 48, 22, OZ + 58), 182.34, -1.10, roll=0.8, f=650, size=(1279, 725),
                 gamma=0.0, pre=["function kwt:pose/stand"], key=(-0.55, 0.75, 0.62), fill=(0.1, 0.25, -0.12))
