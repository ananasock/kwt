"""Bedroom-only clutter props for the reference scene."""
from __future__ import annotations

import numpy as np
from PIL import Image

from . import mats as M, props as P
from .core import Box, Img, Prop, Scene, Solid


def _west_wall_shelves() -> Prop:
    p = Prop("bedroom_wall_shelves", collide=True, sound="wood", label="Wall Shelves")

    p.box(0, 39.0, 0, 3.5, 40.2, 14.0, M.WOOD_DK, up=M.WOOD)
    p.box(0, 44.0, 0, 3.2, 45.2, 14.0, M.WOOD_DK, up=M.WOOD)
    for z in (1.0, 6.5, 12.0):
        p.box(0, 37.0, z, 0.9, 44.2, z + 0.75, M.WOOD_DK)
        p.box(0, 38.4, z, 3.0, 39.0, z + 0.75, M.WOOD_DK)
        p.box(0, 43.4, z, 2.7, 44.0, z + 0.75, M.WOOD_DK)

    p.box(0.7, 40.2, 3.6, 2.7, 40.7, 8.8, Solid("#2a211b"), up=Solid("#30271e"))
    p.box(1.0, 40.7, 4.0, 2.3, 40.95, 8.2, Solid("#bd8d28"))
    p.box(0.8, 40.2, 9.1, 2.8, 43.8, 12.8, Solid("#53613a"), up=Solid("#687449"))
    p.box(0.8, 45.2, 1.0, 2.5, 46.5, 6.0, Solid("#514332"), up=Solid("#746044"))
    p.box(0.9, 46.5, 1.4, 2.4, 46.75, 5.5, Solid("#25211c"))
    return p


def _white_terraced_heap() -> Prop:
    p = Prop("bedroom_white_terraced_heap", collide=True, sound="wool", label="White Bed Heap")
    p.box(0, 0, 0, 34, 5, 36, M.WHITE2)
    p.box(1, 5, 1, 33, 9, 35, M.HEAP)
    p.box(2, 9, 2, 32, 13, 34, M.WHITE2)

    nx, nz = 28, 30
    top = np.zeros((nz, nx), dtype=int)
    for j in range(nz):
        for i in range(nx):
            edge = min(i, j, nx - 1 - i, nz - 1 - j)
            h = min(3, 1 + edge // 2)
            if h > 1 and (i * 3 + j * 5) % 19 == 0:
                h -= 1
            top[j, i] = h
    P.mound(p, 3, 13, 3, top, M.HEAP)

    p.box(2.6, 14.0, 3.0, 10.8, 16.1, 10.2, M.OFFWHITE)
    p.box(3.4, 16.1, 3.8, 10.0, 17.0, 9.5, M.WHITE)
    p.box(4.0, 17.0, 4.3, 9.2, 17.35, 9.0, M.OFFWHITE)
    p.box(11.4, 14.4, 4.2, 16.0, 16.4, 9.7, M.WHITE2)
    p.box(12.0, 16.4, 4.8, 15.6, 16.9, 9.0, M.WHITE)
    return p


def _short_food_bucket() -> Prop:
    source = P.bucket("bedroom_food_bucket", chips=False)
    p = Prop("bedroom_food_bucket", collide=False, sound="wool", label="Food Bucket")
    for box in source.boxes:
        a, b = box.a.copy(), box.b.copy()
        a[1] *= 0.62
        b[1] *= 0.62
        p.boxes.append(Box(a, b, box.faces, box.rot, box.shade))
    return p


def _bucket_toppings() -> Prop:
    p = Prop("bedroom_bucket_toppings", collide=False, label="Bucket Snacks")
    p.box(0.2, 0, 0.6, 1.6, 0.36, 1.8, P.CHIP[0])
    p.box(1.8, 0, 1.1, 3.0, 0.3, 2.0, P.CHIP[2])
    p.box(3.0, 0, 0.3, 4.1, 0.28, 1.4, P.CHIP[1])
    p.box(2.2, 0.12, 2.1, 3.3, 0.42, 3.4, P.CHIP[0])
    return p


def _black_snack_tray() -> Prop:
    p = Prop("bedroom_black_snack_tray", collide=False, sound="stone", label="Black Snack Tray")
    black = Solid("#17181b")
    rim = Solid("#292a2d")
    p.box(0, 0, 0, 13, 0.65, 8, black, up=Solid("#101114"))
    p.box(0, 0.65, 0, 13, 1.05, 0.5, rim)
    p.box(0, 0.65, 7.5, 13, 1.05, 8, rim)
    p.box(0, 0.65, 0.5, 0.5, 1.05, 7.5, rim)
    p.box(12.5, 0.65, 0.5, 13, 1.05, 7.5, rim)

    p.box(1.3, 0.68, 1.1, 5.8, 1.12, 4.2, Solid("#272321"), up=Solid("#342d29"))
    p.box(3.1, 1.12, 2.0, 6.5, 1.42, 4.0, Solid("#1e1b19"))
    p.box(7.2, 0.68, 2.5, 10.8, 1.02, 6.3, Solid("#ded7c8"), up=Solid("#eee8da"))
    p.box(8.0, 1.02, 3.0, 10.1, 1.34, 5.8, Solid("#b89247"))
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


def _blue_gold_rug(nx: int = 44, nz: int = 34) -> Prop:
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
    _add_carton(
        p,
        60.7,
        37.9,
        5.5,
        14.0,
        3.1,
        Solid("#7b5f3e"),
        Solid("#95764d"),
        Solid("#6c5237"),
        Solid("#b49a70"),
    )

    x, z, w, h, d = 62.7, 31.9, 3.7, 11.0, 3.4
    p.box(
        x,
        0,
        z,
        x + w,
        h,
        z + d,
        Solid("#e5dfd0"),
        up=Solid("#f1ead9"),
        north=Solid("#ece5d6"),
        south=Solid("#ece5d6"),
        east=Solid("#dbd3c2"),
        west=Solid("#dbd3c2"),
    )
    p.box(x + 0.25, 1.0, z + d - 0.03, x + 0.9, h - 0.6, z + d + 0.04, Solid("#a9312b"))
    p.box(x + w - 0.9, 1.0, z + d - 0.03, x + w - 0.25, h - 0.6, z + d + 0.04, Solid("#a9312b"))
    p.box(x + 0.2, h, z + 0.2, x + w - 0.2, h + 0.12, z + d - 0.2, Solid("#e9e2d3"))
    p.box(x + w * 0.48, h + 0.12, z + 0.2, x + w * 0.52, h + 0.2, z + d - 0.2, Solid("#b59e7c"))

    _add_carton(
        p,
        69.7,
        28.3,
        4.3,
        9.0,
        3.8,
        Solid("#826342"),
        Solid("#9d7b50"),
        Solid("#735638"),
        Solid("#b79b6c"),
    )
    return p


def _floor_wrapper() -> Prop:
    p = Prop("bedroom_floor_wrapper", collide=False, label="Snack Wrapper")
    p.box(0, 0, 0, 3.4, 0.28, 2.3, Solid("#a9342e"), up=Solid("#d5ad35"))
    p.box(0.4, 0.28, 0.2, 2.8, 0.42, 1.8, Solid("#d7b640"))
    p.box(1.0, 0.42, 0.4, 2.0, 0.5, 1.5, Solid("#e9d8a1"))
    return p


def place(scene: Scene, ox: float, oz: float) -> None:
    scene.place(_blue_gold_rug(), ox + 24, 0, oz - 12, anchor="origin")
    scene.place(_white_terraced_heap(), ox + 2, 0, oz - 2, anchor="origin")
    scene.place(_west_wall_shelves(), ox - 14.25, 0, oz - 24, anchor="origin")

    scene.place(_short_food_bucket(), ox + 22.5 - 8, 16 - 2.0 * 0.62, oz + 21.0 - 8, anchor="origin")
    scene.place(_bucket_toppings(), ox + 20.5, 19.2, oz + 19.0, anchor="origin")
    scene.place(_black_snack_tray(), ox + 20, 16, oz + 24, anchor="origin")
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
