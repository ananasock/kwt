"""Bedroom-only clutter props for the reference scene."""
from __future__ import annotations

import numpy as np
from PIL import Image

from . import mats as M, props as P
from .core import Img, Prop, Scene, Solid


def _west_wall_shelves() -> Prop:
    p = Prop("bedroom_wall_shelves", collide=True, sound="wood", label="Wall Shelves")

    p.box(0, 39.0, 0, 4.2, 40.2, 8.0, M.WOOD_DK, up=M.WOOD)
    p.box(0, 44.0, 0, 3.9, 45.2, 8.0, M.WOOD_DK, up=M.WOOD)
    for z in (0.8, 3.7, 6.6):
        p.box(0, 37.0, z, 0.9, 44.2, z + 0.75, M.WOOD_DK)
        p.box(0, 38.4, z, 3.5, 39.0, z + 0.75, M.WOOD_DK)
        p.box(0, 43.4, z, 3.2, 44.0, z + 0.75, M.WOOD_DK)

    p.box(0.7, 40.2, 0.7, 2.7, 40.7, 4.0, Solid("#2a211b"), up=Solid("#30271e"))
    p.box(1.0, 40.7, 1.1, 2.3, 40.95, 3.5, Solid("#bd8d28"))
    p.box(0.8, 40.2, 4.5, 3.0, 43.8, 7.2, Solid("#53613a"), up=Solid("#687449"))
    p.box(0.8, 45.2, 0.7, 2.5, 46.5, 4.0, Solid("#514332"), up=Solid("#746044"))
    p.box(0.9, 46.5, 1.0, 2.4, 46.75, 3.5, Solid("#25211c"))
    return p


def _white_terraced_heap() -> Prop:
    p = Prop("bedroom_white_terraced_heap", collide=True, sound="wool", label="White Bed Heap")
    # Broad folds hang vertically down the exposed side; the top carries the plates.
    warm = [Solid(c) for c in ("#838265", "#a5a07d", "#bbb591", "#b8ad86")]
    rng = np.random.default_rng(214)
    for j in range(28):
        z = 6 + j
        fold = 1.0 * np.cos(j * 1.55) + 0.6 * np.cos(j * 0.91)
        reach = 29.2 + 3.5 * np.exp(-((z-19)/9)**2) - 0.035 * max(0, z-22)**1.4
        for y in range(16):
            end = reach + fold * (0.5 + 0.65 * (15-y)/15) - 0.30 * max(0, y-11)
            mat = warm[int(np.clip(round(1.8 + fold * 0.72 + rng.uniform(-0.22,0.22)), 0, 3))]
            p.box(-3, y, z, round(end*2)/2, y+1, z+1, mat)
    p.box(-2, 16, 10, 17, 16.7, 22, warm[2])
    p.box(0.5, 16.7, 11.5, 13.5, 17.4, 19.5, warm[3])
    return p


def _takeout():
    p = Prop("bedroom_takeout", collide=False, label="Striped Takeout Carton")
    cream, red = Solid("#c9bc91"), Solid("#b34d2a")
    p.box(0, 0, 0, 5.9, 2.5, 4.8, cream, up="#a27945")
    for x in (0.35, 2.55, 4.75):
        p.box(x, 0.12, 4.78, x+0.72, 2.5, 4.85, red)
        p.box(x, 0.12, -0.05, x+0.72, 2.5, 0.02, red)
    for x in (-0.1, 5.7):
        p.box(x, 2.45, -0.08, x+0.3, 2.85, 4.88, cream)
    for z in (-0.08, 4.58):
        p.box(0.2, 2.45, z, 5.7, 2.85, z+0.3, cream)
    return p


def _black_snack_tray() -> Prop:
    p = Prop("bedroom_black_snack_tray", collide=False, sound="stone", label="Black Snack Tray")
    black = Solid("#17181b")
    rim = Solid("#292a2d")
    p.box(0, 0, 0, 10, 0.48, 5, black, up=Solid("#101114"))
    p.box(0, 0.48, 0, 10, 0.8, 0.5, rim)
    p.box(0, 0.48, 4.5, 10, 0.8, 5, rim)
    p.box(0, 0.48, 0.5, 0.5, 0.8, 4.5, rim)
    p.box(9.5, 0.48, 0.5, 10, 0.8, 4.5, rim)

    p.box(1.3, 0.68, 1.1, 5.8, 1.12, 4.2, Solid("#272321"), up=Solid("#342d29"))
    p.box(3.1, 1.12, 2.0, 6.5, 1.42, 4.0, Solid("#1e1b19"))
    p.box(6.8, 0.48, 1.5, 9.4, 0.94, 4, Solid("#ded7c8"), up=Solid("#eee8da"))
    p.box(7.3, 0.94, 2, 9, 1.2, 3.6, Solid("#b89247"))
    return p


def _bed_snacks() -> Prop:
    p = Prop("bedroom_bed_snacks", collide=False, label="Scattered Bed Snacks")
    pieces = (
        (16.0, 16.0, 18.5, 1.3, 0.45, 1.0, P.CHIP[0]),
        (18.0, 16.0, 20.3, 1.1, 0.32, 1.3, P.CHIP[2]),
        (26.5, 16.0, 19.0, 1.5, 0.48, 1.1, P.CHIP[1]),
        (29.2, 16.0, 21.0, 1.1, 0.38, 1.4, Solid("#a64d36")),
        (17.3, 16.0, 25.0, 1.5, 0.35, 0.9, Solid("#e2d6bc")),
        (24.0, 16.0, 26.0, 1.0, 0.5, 1.2, P.CHIP[0]),
        (30.5, 16.0, 26.0, 1.4, 0.32, 1.0, Solid("#72844c")),
        (20.1, 16.0, 27.6, 0.9, 0.42, 1.0, Solid("#d29423")),
    )
    for x, y, z, w, h, d, mat in pieces:
        p.box(x, y, z, x + w, y + h, z + d, mat)
    return p


def _blue_gold_rug(nx: int = 32, nz: int = 47) -> Prop:
    p = Prop("bedroom_blue_gold_rug", collide=False, sound="wool", label="Blue and Gold Rug")
    navy = (11, 24, 70)
    blue = (24, 47, 117)
    blue2 = (30, 61, 139)
    gold = (211, 169, 44)
    gold2 = (235, 194, 65)
    arr = np.zeros((nz, nx, 3), dtype=np.uint8)
    for j in range(nz):
        for i in range(nx):
            edge = min(i, j, nx - 1 - i, nz - 1 - j)
            if edge == 0:
                color = navy
            elif edge == 1:
                color = blue
            elif edge == 2:
                color = gold
            elif edge == 3:
                color = navy
            else:
                u, v = (i - 4) % 10, (j - 4) % 12
                key = (
                    (u in (1, 2) and 2 <= v <= 9)
                    or (u in (3, 4) and v in (1, 2, 9, 10))
                    or (u in (5, 6) and 3 <= v <= 10)
                    or (u in (7, 8) and v in (2, 3, 8, 9))
                )
                if key:
                    color = gold2 if (i + j) % 4 == 0 else gold
                else:
                    color = blue2 if (i + j) % 3 == 0 else blue
            arr[j, i] = color
    p.box(0, 0, 0, nx, 0.5, nz, Solid("#0b1846"), up=Img(Image.fromarray(arr, "RGB")))
    return p


def _add_carton(
    p: Prop,
    x: float,
    z: float,
    width: float,
    height: float,
    depth: float,
    body: Solid,
    top: Solid,
    side: Solid,
    tape: Solid,
) -> None:
    p.box(x, 0, z, x + width, height, z + depth, body, up=top, north=side, south=side, east=side, west=side)
    p.box(x + 0.35, height, z + 0.2, x + width - 0.35, height + 0.12, z + depth - 0.2, top)
    p.box(x + width * 0.48, height + 0.12, z + 0.2, x + width * 0.52, height + 0.2, z + depth - 0.2, tape)


def _floor_cartons() -> Prop:
    p = Prop("bedroom_floor_cartons", collide=True, sound="wood", label="Floor Cartons")
    brown, pale, side = Solid("#8d7650"), Solid("#b8a684"), Solid("#706345")
    _add_carton(p, 62.5, 31.8, 4.5, 9.5, 4.0, brown, pale, side, pale)
    _add_carton(p, 67.7, 24.4, 2.6, 6.8, 2.2, pale, pale, side, pale)
    p.box(63.0, 0, 24.0, 66.4, 6.4, 27, "#cabf9c")
    for x in (63.2, 65.4):
        p.box(x, 0.4, 27, x+0.7, 6.1, 27.1, "#a4522f")
    return p


def _floor_wrapper() -> Prop:
    p = Prop("bedroom_floor_wrapper", collide=False, label="Snack Wrapper")
    p.box(0, 0, 0, 3.4, 0.28, 2.3, Solid("#a9342e"), up=Solid("#d5ad35"))
    p.box(0.4, 0.28, 0.2, 2.8, 0.42, 1.8, Solid("#d7b640"))
    p.box(1.0, 0.42, 0.4, 2.0, 0.5, 1.5, Solid("#e9d8a1"))
    return p


def place(scene: Scene, ox: float, oz: float) -> None:
    scene.place(_blue_gold_rug(), ox + 26.6, 0, oz - 10, anchor="origin")
    scene.place(_white_terraced_heap(), ox, 0, oz, anchor="origin")
    scene.place(_west_wall_shelves(), ox - 14.25, 0, oz - 16, anchor="origin")

    scene.place(_takeout(), ox + 15.4, 16, oz + 10.0, anchor="origin")
    scene.place(_black_snack_tray(), ox + 20.4, 16, oz + 21.1, anchor="origin")
    scene.place(_bed_snacks(), ox, 0, oz, anchor="origin")

    scene.place(
        P.crumbs(
            "bedroom_rug_crumbs",
            [M.WHITE, M.OFFWHITE, M.GREY, P.CHIP[0], P.CHIP[2]],
            n=14,
            spread=(4.5, 4.5),
            seed=213,
            size=(0.7, 1.35),
        ),
        ox + 39,
        0,
        oz + 6,
    )
    scene.place(
        P.crumbs(
            "bedroom_east_floor_crumbs",
            [M.WHITE2, M.OFFWHITE, M.GREY, P.CHIP[1], Solid("#c99a35")],
            n=12,
            spread=(4.0, 4.5),
            seed=71,
            size=(0.65, 1.3),
        ),
        ox + 61,
        0,
        oz + 5,
    )
    scene.place(_floor_wrapper(), ox + 58, 0, oz + 9, anchor="origin")
    scene.place(_floor_cartons(), ox, 0, oz, anchor="origin")
