"""Frame 1 workstation props, authored in the bedroom's local scene axes."""
from . import mats as M
from . import props as P
from .core import Prop, Solid, mat_r, mat_s, mat_t


WALL_X = 93.6
TABLE_TOP = 17


def desk():
    p = Prop("workstation_desk", collide=False, sound="wood", label="Workstation Desk")
    side, top, shadow = Solid("#a9d4ce"), Solid("#a4d3d4"), Solid("#839d9a")
    p.box(81.7, 15.4, -13, WALL_X, TABLE_TOP, 18.4, side, up=top, down=shadow)
    p.box(82.1, 14.5, -12.6, 93.0, 15.4, 18.0, side)
    for z in (-12.5, 17):
        p.box(82.2, 0, z, 93.2, 15.4, z + 1.4, side)
    p.box(88.3, 0, 2.0, 89.3, 15.4, 3.5, shadow)
    return p


def wall_notes():
    p = Prop("workstation_wall_notes", collide=False, sound="wool", label="Pinned Notes")
    cards = [(-15.5, -7.5, 30.7, 41), (-6.2, 0.8, 38.6, 43.3), (-5.0, 2.0, 31.6, 37.4),
             (3.5, 12.5, 32, 37.1), (13.3, 19.7, 33.5, 42.7)]
    pin = Solid("#334575")
    for i, (z1, z2, y1, y2) in enumerate(cards):
        paper = Solid("#9cb7ad" if i % 2 == 0 else "#adc4b8")
        p.box(WALL_X - 0.45, y1, z1, WALL_X - 0.18, y2, z2, paper)
        for row in range(int((y2 - y1 - 1) / 1.5)):
            y = y2 - 1.7 - row * 1.5
            length = (z2 - z1) * (0.60 if (row + i) % 3 else 0.39)
            p.box(WALL_X - 0.50, y, z1 + 0.75, WALL_X - 0.45, y + 0.52,
                  z1 + 0.75 + length, "#535e5d")
        mid = (z1 + z2) / 2
        p.box(WALL_X - 0.83, y2 - 0.65, mid - 0.52, WALL_X - 0.45, y2 + 0.15, mid + 0.52, pin)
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
    p = Prop("workstation_desktop_items", collide=False, label="Desk Accessories")
    p.box(81.9, 17, -12.5, 86.2, 17.32, -3.1, "#62523c", up="#b99d77")
    p.box(82.1, 17.32, -12.0, 86, 17.55, -4.0, "#a8af99")
    p.box(83.1, 17, 9.5, 87.1, 17.54, 16.8, "#232d2c")
    for i in range(4):
        for j in range(8):
            x, z = 83.4 + i * 0.83, 10.0 + j * 0.79
            p.box(x, 17.54, z, x + 0.62, 17.7, z + 0.56, "#343c39")
    return p


def monitor(name, width, height):
    p = Prop(name, collide=False, sound="glass", label=name.replace("_", " ").title())
    frame = Solid("#171f20")
    screen = Solid("#080b0d")
    p.box(-width * 0.17, 0, -1.6, width * 0.17, 0.6, 1.6, frame, up=M.DARK)
    p.box(-0.65, 0.4, 0.1, 0.65, 3.1, 1.4, frame)
    p.box(-width / 2, 3.0, 0, width / 2, 3.0 + height, 1.35, frame,
          north=frame, south=frame)
    p.box(-width / 2 + 0.75, 3.8, -0.12, width / 2 - 0.75,
          3.0 + height - 0.75, -0.02, screen, north=screen)
    return p


def chair():
    p = Prop("workstation_chair", collide=False, sound="metal", label="Swivel Chair with Hoodie")
    frame = Solid("#171f20")
    wheel = Solid("#171a1d")
    orange = Solid("#c56c39")
    orange_light = Solid("#dd8243")
    cushion = Solid("#26325a")
    cloth = Solid("#c7d8db")
    cloth_light = Solid("#f1f5f1")
    cloth_shadow = Solid("#8f9d9e")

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

    p.box(-7.3, 13.2, 4.2, -5.7, 24.0, 7.1, orange, west=orange_light)
    p.box(5.7, 13.2, 4.2, 7.3, 24.0, 7.1, orange, east=orange_light)
    for side in (-1, 1):
        p.box(side*5.5-0.9, 23.8, 4.4, side*5.5+0.9, 26.4, 6.8, orange)
        p.box(side*4.5-0.8, 26.3, 4.5, side*4.5+0.8, 27.7, 6.8, orange)
    p.box(-5.7, 14.0, 4.35, 5.7, 26.4, 7.2, frame,
          south=Solid("#171a1e"))
    # The hood drapes diagonally over the top rail with a scooped neck and two loose ends.
    crown = ((-6, -5, 20.8, 24.6, 2.95), (-5, -4, 19.25, 25.7, 2.45),
             (-4, -3, 18.4, 26.65, 1.95), (-3, -2, 20.6, 27.45, 1.9),
             (-2, -.75, 21.55, 28.1, 1.75), (-.75, 1.4, 21.9, 28.8, 1.7),
             (1.4, 2.9, 21.4, 28.95, 1.8), (2.9, 4.0, 19.15, 28.7, 2.2),
             (4, 4.95, 18.7, 27.25, 2.6), (4.95, 5.6, 20.45, 25.8, 3.05))
    for i, (x1, x2, low, high, depth) in enumerate(crown):
        face = P.pix(["ml", "ll", "lm", "mm", "ms", "ss", "ms", "ml"],
                     dict(l="#e1e6e2", m="#c4d3d4", s="#9cabad")) if i < 4 else cloth
        p.box(x1, low, depth, x2, high, 6.3, cloth, north=face, up=cloth_light, down=cloth_shadow)
        if 1 < i < 8:
            p.box(x1, high-.64, depth-.26, x2, high, depth+.03, cloth, north=cloth_light, up=cloth_light)
    for x, lift, w in ((-5.1, .3, 4.25), (1.0, 0, 4.35)):
        p.box(x, 12, -6.3, x+w, 14+lift, 2, cushion, up="#33436c")
        p.box(x, 5.05+lift, -6.3, x+w, 12.1, -2.9, cushion, north="#334067")
        p.box(x+.5, 5.15+lift, -6.58, x+w-.95, 10.9, -6.29, "#303e67", north="#394870")
        p.box(x, 11.45, -6.65, x+w, 12.35, -6.25, "#243357", up="#455179")
        p.box(x, 4.73+lift, -6.3, x+w, 5.36+lift, -2.9, "#151e34")
    return p


def place(scene, ox, oz):
    for prop in (desk(), wall_notes(), desktop_items()):
        scene.place(prop, ox, 0, oz, anchor="origin")
    scene.place(underdesk_storage(), ox + 6.5, 0, oz - 15.0, anchor="origin")
    mug = P.color_mug("bedroom_mug", art_side="south")
    scene.display(mug, mat_t(ox + 85.15, TABLE_TOP, oz + 7.2) @ mat_s(1.1, .78, 1) @ mat_r("y", -20) @ mat_t(-8, 0, -8))

    for name, x, z, width, angle in (("a", 85.6, -3.1, 17.3, 130), ("b", 91.4, 11.0, 14.5, 97)):
        pos = (ox + x, TABLE_TOP, oz + z)
        scene.display(monitor("workstation_monitor_" + name, width, 10), mat_t(*pos) @ mat_r("y", angle))
    pos = (ox + 70.1, 0, oz + 1.4)
    scene.display(chair(), mat_t(*pos) @ mat_r("y", 176), bright=(8, 11))
