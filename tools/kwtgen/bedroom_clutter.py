"""Bedroom-only clutter props for the reference scene."""
from __future__ import annotations

import numpy as np
from PIL import Image

from . import mats as M, props as P
from .core import Img, Prop, Scene, Solid, mat_r, mat_s, mat_t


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
    # The near end has broad horizontal folds, with flutes on the long exposed side.
    warm = [Solid(c) for c in ("#908773", "#b3a78c", "#cac0a3", "#d2c5a5")]
    for j in range(28):
        z = 6 + j
        for y in range(16):
            fold = .72*np.cos(j*.93 + y*.06) + .46*np.cos(j*.46-y*.07)
            ridge = 1.05*np.cos(y*.96 + j*.13) * (j/28)**1.6
            reach = 28.8 + 3.4*np.exp(-((z-19)/9)**2) - .039*max(0, z-22)**1.55
            x2 = round(2*(reach + fold*(.45+.60*(15-y)/15) + ridge - .33*max(0, y-11))) / 2
            material = warm[int(np.clip(round(1.85+.57*fold+.37*ridge), 0, 3))]
            z2 = z+1 if j < 27 else z+1+.5*round(1.5*np.cos(y*.9)+.75*np.sin(y*.54))
            p.box(-3, y, z, x2, y+1, z2, material)
    p.box(-2, 16, 8, 15, 16.46, 17, warm[2])
    p.box(1, 16.46, 9, 12.6, 17.05, 15.6, warm[3])
    return p


def _takeout():
    p = Prop("bedroom_takeout", collide=False, label="Striped Takeout Carton")
    cream, red = Solid("#f5dfb5"), Solid("#de3b22")
    print_art = P.pix(["wrwwrrwwrrww", "rrwkkwrrrwwr", "rrwkwkrrrwwr", "rrwwkkrrrwwr"],
                      dict(w="#f2deb9", r="#dc3820", k="#302522"))
    p.box(0, 0, 0, 5.9, 2.5, 4.8, cream, up="#eadbb8", south=print_art, east=print_art)
    for z in (.36, 2.5):
        p.box(5.9, .22, z, 5.95, 2.18, z+.64, red)
    p.box(.08, 2.50, .03, 5.83, 2.66, 4.73, cream)
    p.box(.28, 2.66, .20, 4.77, 2.77, 3.8, "#d9c5a1")
    return p


def _black_snack_tray() -> Prop:
    p = Prop("bedroom_black_snack_tray", collide=False, label="Black Gamepad")
    body, top, bezel = "#171c1c", "#252c29", "#35413b"
    p.box(20.8, 16.12, 25.1, 28.4, 16.65, 27.65, body, up=top)
    p.box(21.5, 16.64, 24.5, 27.6, 17.0, 26.25, top, up=bezel)
    for x in (20.9, 26.7):
        p.box(x, 16.12, 27.5, x+1.65, 16.75, 29.1, body, up=top)
    for x, z in ((22.9, 25.6), (25.3, 26.5)):
        p.box(x, 16.96, z, x+.95, 17.3, z+.95, bezel, up="#313a34")
    for x,z in ((26.2,25.1),(26.7,25.55),(26.0,26.0)):
        p.box(x, 16.97, z, x+.3, 17.14, z+.3, "#617164")
    return p


def _bed_snacks() -> Prop:
    p = Prop("bedroom_bed_snacks", collide=False, label="Scattered Bed Snacks")
    for x, z, w, d, h, c in (
        (20.9, 16.7, 1.6, 1.15, .87, "#e9bc36"), (22.1, 18.2, 1.7, 1.12, .94, "#c74e20"),
        (23.7, 17.4, 1.5, .85, .72, "#ffd237"), (26.1, 19.1, 1.8, 1.25, .80, "#e6af24"),
        (28.6, 18.45, 1.7, 1.12, .78, "#f7c737"), (27.4, 20.2, 1.35, 1.25, .86, "#b6b735"),
        (29.9, 20.3, 1.4, 1.12, .79, "#e3bd65"), (25.8, 22.0, 1.6, 1.15, .86, "#ebdec3"),
        (28.25, 22.9, 1.3, 1.18, .91, "#fbedd2"), (29.7, 23.7, 1.55, 1.2, .90, "#eee3c7"),
        (26.35, 24.1, 1.3, .92, .57, "#e4cca9"), (30.1, 22.4, .91, .83, .67, "#e2b654")):
        p.box(x, 16.01, z, x+w, 16.01+h, z+d, c)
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

    carton = _takeout()
    scene.display(carton, mat_t(ox+18.9, 16.05, oz+12.2) @ mat_r("y", -5) @ mat_s(.84, 1, .82), bright=(10, 8))
    scene.display(carton, mat_t(ox+23.4, 16.05, oz+15.2) @ mat_r("y", 4) @ mat_s(.41, .65, .49),
                  bright=(10, 8))
    scene.display(_black_snack_tray(), mat_t(ox+4.1, 0, oz+1.5), bright=(9, 7))
    scene.display(_bed_snacks(), mat_t(ox, 0, oz), bright=(11, 7))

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
