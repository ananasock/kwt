"""Frame 1 workstation props, authored in the bedroom's local scene axes."""
from . import mats as M
from . import props as P
from .core import Prop, Solid, mat_r, mat_t


WALL_X = 83
TABLE_TOP = 18


def desk():
    p = Prop("workstation_desk", collide=False, sound="wood", label="Workstation Desk")
    p.box(73.5, 16.5, 0, WALL_X, TABLE_TOP, 32, M.WHITE, up=M.WHITE2, down=M.CAB_LIGHT,
          west=M.WHITE2, east=M.GREY)
    p.box(74, 15.2, 0.6, 82.5, 16.5, 31.4, M.OFFWHITE, west=M.WHITE, east=M.GREY)

    # End trestles and the visible inner support sit below the thin worktop.
    for z1, z2 in ((1.5, 3.0), (28.7, 30.2)):
        p.box(74.1, 0, z1, 82.2, 16.5, z2, M.WHITE, west=M.WHITE2, east=M.GREY)
    p.box(79.3, 0, 18.8, 81.2, 16.5, 20.4, M.WHITE, west=M.WHITE2, east=M.GREY)
    for z in (1.9, 29.1):
        p.box(75.0, 0, z, 81.2, 0.5, z + 0.7, M.DARK)
    return p


def wall_notes():
    p = Prop("workstation_wall_notes", collide=False, sound="wool", label="Pinned Notes")
    cards = (
        (0.7, 5.8, 32.0, 40.0, "#d8d9d5"),
        (6.3, 11.6, 34.0, 42.0, "#e0e1dd"),
        (12.1, 17.2, 31.0, 39.5, "#cfd2d0"),
        (17.8, 23.0, 33.0, 41.5, "#dedfdb"),
        (23.6, 29.0, 30.0, 38.5, "#d5d7d4"),
    )
    pin = Solid("#58728a")
    for i, (z1, z2, y1, y2, color) in enumerate(cards):
        paper = Solid(color)
        p.box(WALL_X - 0.48, y1, z1, WALL_X - 0.18, y2, z2, paper,
              west=paper, east=M.GREY)
        ink = Solid((105, 110, 111) if i % 2 == 0 else (119, 122, 122))
        for row, inset in enumerate((1.2, 2.5, 3.8, 5.1)):
            y = y1 + inset
            if y + 0.18 < y2 - 0.4:
                end = z2 - (0.8 if row % 2 else 1.5)
                p.box(WALL_X - 0.72, y, z1 + 0.55, WALL_X - 0.58, y + 0.16,
                      end, ink, west=ink)
        p.box(WALL_X - 0.86, y2 - 0.65, (z1 + z2) / 2 - 0.32,
              WALL_X - 0.42, y2 + 0.05, (z1 + z2) / 2 + 0.32, pin)
    return p


def _tray(p, x1, y1, z1, x2, y2, z2, color):
    side = Solid(color)
    p.box(x1, y1, z1, x2, y1 + 0.35, z2, side, up=M.CAB_DARK2)
    p.box(x1, y1 + 0.35, z1, x2, y2, z1 + 0.42, side)
    p.box(x1, y1 + 0.35, z2 - 0.42, x2, y2, z2, side)
    p.box(x2 - 0.42, y1 + 0.35, z1, x2, y2, z2, side)
    p.box(x1, y1 + 0.35, z1 + 0.42, x1 + 0.3, y1 + 1.05, z2 - 0.42, side)


def underdesk_storage():
    p = Prop("workstation_open_storage", collide=False, sound="wood", label="Open Desk Storage")
    shell = M.CAB_LIGHT
    p.box(80.9, 1.0, 8.2, 81.8, 14.0, 19.2, shell, west=M.CAB_LIGHT2)
    p.box(77.2, 1.0, 8.2, 81.8, 1.8, 19.2, M.WHITE)
    p.box(77.2, 5.4, 8.2, 81.8, 6.1, 19.2, M.WHITE)
    p.box(77.2, 10.3, 8.2, 81.8, 11.0, 19.2, M.WHITE)
    p.box(77.2, 1.0, 8.2, 77.9, 14.0, 9.0, shell)
    p.box(77.2, 1.0, 18.4, 77.9, 14.0, 19.2, shell)
    _tray(p, 76.4, 1.9, 9.3, 80.7, 4.8, 18.1, "#777b7d")
    _tray(p, 76.4, 6.2, 9.3, 80.7, 9.8, 18.1, "#85898a")
    p.box(76.8, 2.3, 10.0, 79.9, 2.7, 16.8, M.CAB_DARK)
    p.box(76.9, 6.6, 10.0, 79.7, 7.0, 16.5, M.OFFWHITE)

    # A small open carton and its folded flaps rest under the outer end of the desk.
    cardboard = Solid("#a77b4f")
    edge = Solid("#c39a68")
    p.box(74.5, 0, 21.2, 80.8, 0.55, 27.2, cardboard, up=Solid("#785638"))
    p.box(74.5, 0.45, 21.2, 75.1, 6.2, 27.2, cardboard, west=edge)
    p.box(80.2, 0.45, 21.2, 80.8, 6.2, 27.2, cardboard, east=edge)
    p.box(75.1, 0.45, 21.2, 80.2, 6.2, 21.8, cardboard, north=edge)
    p.box(75.1, 0.45, 26.6, 80.2, 6.2, 27.2, cardboard, south=edge)
    p.box(74.7, 6.0, 21.0, 77.7, 6.5, 21.7, edge)
    p.box(77.8, 6.0, 26.7, 80.7, 6.5, 27.4, edge)
    return p


def desktop_items():
    p = Prop("workstation_desktop_items", collide=False, sound="wood", label="Desk Accessories")
    p.box(74.6, TABLE_TOP, 12.0, 78.1, 18.55, 21.6, M.DARK, up=M.CAB_DARK2)
    key = M.METAL
    for row in range(4):
        x1 = 74.8 + row * 0.67
        for col in range(13):
            z1 = 12.35 + col * 0.67
            p.box(x1, 18.55, z1, x1 + 0.43, 18.76, z1 + 0.43, key)
    p.box(75.1, TABLE_TOP, 22.1, 77.0, 19.0, 24.4, M.BLACK, up=M.GREY)
    p.box(75.9, 18.98, 22.6, 76.15, 19.08, 23.1, M.CAB_DARK)

    book = Solid("#647c75")
    pages = Solid("#d5d0c5")
    p.box(77.2, TABLE_TOP, 25.1, 81.8, 18.65, 30.8, Solid("#6a5d4a"), up=pages)
    p.box(77.45, 18.65, 25.35, 81.55, 18.95, 30.55, pages)
    p.box(78.0, 18.95, 25.8, 81.4, 19.55, 30.0, book, up=Solid("#829388"))
    p.box(78.2, 19.55, 26.0, 81.2, 19.75, 29.8, pages)
    return p


def monitor(name, width, height):
    p = Prop(name, collide=False, sound="glass", label=name.replace("_", " ").title())
    frame = Solid("#202326")
    screen = Solid("#080b0d")
    p.box(-width * 0.28, 0, -2.8, width * 0.28, 0.6, 3.0, frame, up=M.DARK)
    p.box(-0.65, 0.4, 0.1, 0.65, 3.1, 1.4, frame)
    p.box(-width / 2, 3.0, 0, width / 2, 3.0 + height, 1.35, frame,
          north=frame, south=frame)
    p.box(-width / 2 + 0.75, 3.8, -0.12, width / 2 - 0.75,
          3.0 + height - 0.75, -0.02, screen, north=screen)
    return p


def chair():
    p = Prop("workstation_chair", collide=False, sound="metal", label="Swivel Chair with Hoodie")
    frame = Solid("#202326")
    wheel = Solid("#171a1d")
    orange = Solid("#9c4b20")
    orange_light = Solid("#b96732")
    cushion = Solid("#182331")
    cloth = Solid("#d2d4d1")
    cloth_light = Solid("#e3e4e0")
    cloth_shadow = Solid("#aeb2b2")

    p.box(-0.9, 2.0, -8.0, 0.9, 3.2, 8.0, frame)
    p.box(-8.0, 2.0, -0.9, 8.0, 3.2, 0.9, frame)
    p.box(-1.3, 1.5, -1.3, 1.3, 10.8, 1.3, frame)
    for x, z in ((0, -8), (7.4, 0), (0, 8), (-7.4, 0), (5.3, -5.3)):
        p.box(x - 1.15, 0, z - 0.7, x + 1.15, 1.8, z + 0.7, wheel)
        p.box(x - 0.45, 1.5, z - 0.45, x + 0.45, 2.25, z + 0.45, frame)

    p.box(-6.8, 9.7, -4.5, 6.8, 12.3, 5.4, frame)
    p.box(-6.4, 11.8, -4.6, 6.4, 13.5, 5.0, cushion, up=Solid("#263648"))
    p.box(-5.7, 13.35, -4.0, 5.7, 14.6, 2.6, Solid("#273548"), up=Solid("#344356"))
    p.box(-4.0, 8.0, -6.0, 4.0, 13.5, -4.0, Solid("#263547"), west=Solid("#344356"))

    for sign in (-1, 1):
        p.box(sign * 6.7 - 0.65, 8.2, 2.0, sign * 6.7 + 0.65, 12.8, 3.4, frame)
        p.box(sign * 8.0 - 0.75, 12.0, -3.8, sign * 8.0 + 0.75, 13.4, 4.2, frame)

    back_tilt = ("x", 7, (0, 13.2, 5.5))
    p.box(-7.3, 13.2, 4.2, -5.7, 28.0, 7.5, orange, west=orange_light, rot=back_tilt)
    p.box(5.7, 13.2, 4.2, 7.3, 28.0, 7.5, orange, east=orange_light, rot=back_tilt)
    p.box(-7.3, 27.1, 4.2, 7.3, 29.0, 7.5, orange, up=orange_light, rot=back_tilt)
    p.box(-5.7, 14.0, 4.35, 5.7, 27.4, 7.2, frame,
          south=Solid("#171a1e"), rot=back_tilt)
    p.box(-4.8, 18.8, 7.15, 4.8, 27.5, 8.05, cloth, south=cloth, rot=back_tilt)
    p.box(-3.9, 23.5, 7.85, 3.9, 28.7, 8.8, cloth_light, south=cloth_light,
          up=cloth_light, rot=back_tilt)
    p.box(-2.0, 26.4, 8.78, 2.0, 28.1, 8.95, cloth_shadow,
          south=cloth_shadow, rot=back_tilt)
    p.box(-5.0, 19.8, 7.25, -3.8, 24.2, 8.7, cloth_shadow,
          south=cloth_shadow, rot=back_tilt)
    p.box(3.8, 20.2, 7.25, 5.0, 24.5, 8.7, cloth_shadow,
          south=cloth_shadow, rot=back_tilt)
    p.box(-4.3, 17.4, 7.1, -2.9, 20.2, 8.4, cloth, south=cloth, rot=back_tilt)
    p.box(2.9, 17.8, 7.1, 4.3, 20.5, 8.4, cloth, south=cloth, rot=back_tilt)
    p.box(-4.2, 13.7, -3.2, 4.2, 14.4, 0.2, Solid("#354456"), up=Solid("#415267"))
    return p


def place(scene, ox=96, oz=96):
    """Place the workstation against local east wall x=83, with scene offsets applied."""
    for prop in (desk(), wall_notes(), underdesk_storage(), desktop_items()):
        scene.place(prop, ox, 0, oz, anchor="origin")

    mug = P.color_mug(art_side="west")
    scene.place(mug, ox + 76.8, TABLE_TOP, oz + 7.0, anchor="min")

    for prop, z in (
        (monitor("workstation_monitor_a", 18, 10), 8.8),
        (monitor("workstation_monitor_b", 14, 9), 23.0),
    ):
        pos = (ox + 80.0, TABLE_TOP, oz + z)
        scene.display(prop, mat_t(*pos) @ mat_r("y", 97), anchor=pos)

    chair_pos = (ox + 70.0, 0.0, oz + 6.0)
    scene.display(chair(), mat_t(*chair_pos) @ mat_r("y", -90), anchor=chair_pos)
