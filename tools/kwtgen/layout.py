"""The scene: rooms, prop placement, poses and camera shots.

All coordinates are scene px (16 px = 1 block). Origin: the living room's north-west inner corner on
the floor; x east, y up, z south. "North" is the window wall with the blinds, west the kitchen, east
the TV. The whole scene is turned when placed in the world (see SCENE_TURNS).
"""

from . import bedroom
from . import mats as M
from . import props as P
from .actor import Actor
from .core import Prop, Scene, Solid, mat_r, mat_s, mat_t

ORIGIN = (0, 100, 0)  # world block of the scene origin

# Living room interior, from the metrology of frames 2-4 (docs/SCENE.md).
LW, LD, H = 80, 75, 56
FRIDGE_Z = 63.6  # north face of the fridge; it fills the rest of the wall up to the south wall
# Hall south of the living room. Its west wall continues the edge of the kitchen floor strip.
HALL_W, HALL_E, HALL_S = 16, 76, 160
DOOR_E = 59  # east jamb of the opening between hall and living room
SOUTH_T = 16  # thickness of the wall between living room and hall

SOFA_X0, SOFA_Z0, SOFA_W = 27, 10, 39
SEAT_TOP, SEAT_FRONT = 10, SOFA_X0 + 18
WIN = (4, 6, 78, 48)  # window opening behind the blinds: x1, y1, x2, y2
# Entity lighting for the living room shots: key from the TV, weak fill from above.
TV_KEY = dict(key=(1.0, 0.3, 0.08), fill=(-0.1, 0.45, 0.0))


def shell():
    wall = Prop("wall", solid=True, sound="stone", label="Plaster Wall")
    floor = Prop("floor", solid=True, label="Board Floor")
    kfloor = Prop("kitchen_floor", solid=True, sound="stone", label="Kitchen Floor")
    ceil = Prop("ceiling", solid=True, label="Slat Ceiling")
    X0, X1, Z0, Z1 = -16, LW + 16, -16, HALL_S + 16
    floor.box(16, -16, Z0, X1, 0, Z1, M.FLOOR)
    kfloor.box(X0, -16, Z0, 16, 0, LD, M.KITCHEN_FLOOR)
    floor.box(X0, -16, LD, 16, 0, Z1, M.FLOOR)
    ceil.box(X0, H, Z0, X1, H + 8, Z1, M.CEILING)
    wall.box(X0, 0, Z0, 0, H, LD, M.WALL)  # west
    wx1, wy1, wx2, wy2 = WIN  # north wall around the window opening
    wall.box(0, 0, Z0, wx1, H, 0, M.WALL)
    wall.box(wx2, 0, Z0, LW, H, 0, M.WALL)
    wall.box(wx1, 0, Z0, wx2, wy1, 0, M.WALL)
    wall.box(wx1, wy2, Z0, wx2, H, 0, M.WALL)
    wall.box(LW, 0, Z0, X1, H, LD + SOUTH_T, M.WALL)  # east
    wall.box(X0, 0, LD, HALL_W, H, Z1, M.WALL)  # hall west wall, ends at the living room
    wall.box(DOOR_E, 0, LD, LW, H, LD + SOUTH_T, M.WALL)  # east of the opening
    door_n, door_s = bedroom.OZ + bedroom.DOOR_N, bedroom.OZ + bedroom.DOOR_S
    for z1, y1, z2 in ((LD + SOUTH_T, 0, door_n), (door_n, bedroom.DOOR_H, door_s), (door_s, 0, Z1)):
        wall.box(HALL_E, y1, z1, X1, H, z2, M.WALL)
    wall.box(HALL_W, 0, HALL_S, HALL_E, H, Z1, M.WALL)  # hall south
    return [wall, floor, kfloor, ceil]


def living_room(scene):
    east, south, west = 1, 2, 3  # quarter turns that make a prop face that way
    # The front edge meets the fridge at z=64; its end and two drawer seams fix the run length.
    for z, kind in ((29, "drawers"), (40.5, "oven"), (52, "drawers")):
        scene.place(P.base_cabinet(kind), 0, 0, z, east)
    scene.place(P.counter(34.6), 0, 15, 29, east)
    scene.place(P.counter(25, depth=5.8), 0, 15, 4, east)
    scene.place(P.backsplash(62, 12.4), 0, 16, 2, east)
    scene.place(P.wall_cabinet(16, 13.4), 0, 28.5, 43, east)
    scene.place(P.wall_cabinet(12, 12, tray=True), 0, 29, 5, east)
    scene.place(P.hood(16, H - 28.4), 0, 28.4, 18, east)
    scene.place(P.cooktop(), .8, 16, 41.2, east)
    scene.place(P.counter_shelf(), 0, 16, 3, east)
    scene.place(P.coffee_rack(), .18, 16, 28.8, anchor="origin")
    scene.place(P.dish_stack(), 1, 16, 55, east)
    mug = P.color_mug("counter_mug", art_side="south")
    scene.display(mug, mat_t(6.4, 16, 35.2) @ mat_s(.74, .68, .74) @ mat_t(-8, 0, -8))
    scene.place(P.fridge(LD - FRIDGE_Z), 0, 0, FRIDGE_Z - 0.12)
    scene.place(P.fridge_rack(LD - FRIDGE_Z), 0, 32, FRIDGE_Z)
    scene.place(P.pendant_lamp(H - 43.5 - 6.4), 6 - 8, 43.5, 36 - 8, anchor="origin")

    # --- sofa facing east, blankets
    scene.place(P.sofa(SOFA_W), SOFA_X0, 0, SOFA_Z0, east)
    scene.place(P.arm_throw(), anchor="origin")
    scene.place(P.seat_heap(12, 12, [(6, 5, 6, 6, 3.7, 1.4), (8, 9, 4, 3, 2.4, 1.5)], "seat_heap_north"),
                34, SEAT_TOP, 13.5)
    scene.place(P.remote(), 41 - 8, 10.0, 38.7 - 8, anchor="origin")
    scene.place(P.throw_blanket(), 31, 14, 36, east, anchor="origin")
    scene.place(P.rug(28, 44), 47, 0, 13.5)

    # --- window wall
    scene.place(P.night_view(), anchor="origin")
    scene.place(P.living_window(), anchor="origin")
    scene.place(P.blinds(78, 46), 1, 2, 1, south)
    scene.place(P.header(79), 1, 48, 0, south)
    beams = Prop("beam", label="Ceiling Beam")
    beams.box(0, H - 4, 0, LW, H, 4, M.BEAM)
    beams.box(0, H - 4, 33, LW, H, 37, M.BEAM)
    scene.place(beams, anchor="origin")

    # --- TV wall, console facing west. Console-local x runs north from z=56.
    scene.place(P.tv_stand(), 74, 0, 56, west, anchor="origin")
    scene.display(P.console_glow(), mat_t(74, 13.81, 45.5) @ mat_r("y", 90), bright=True)
    for at in (56, 37):
        scene.display(P.shelf_bounce(), mat_t(74, 8.18, at) @ mat_r("y", 90), bright=(12, 3))
    scene.display(P.orange_figure(), mat_t(76.05, 13.81, 31.43) @ mat_r("y", 90), bright=(14, 2))
    scene.place(P.tv_items(), 74, 0, 56, west, anchor="origin")
    scene.place(P.lava_lamp(), 77 - 8, 8.15, 22.6 - 8, anchor="origin")
    scene.place(P.tv(), 74, 13.8, 49.5, west, anchor="origin")
    scene.display(P.tv_picture(), mat_t(76.4, 16.44, 49.96) @ mat_r("y", 90), bright=True)
    scene.place(P.plant(), 71 - 8, 0, 10.8 - 8, anchor="origin")
    scene.place(P.plant_leaves(), 71 - 8, 7, 10.8 - 8, anchor="origin")
    scene.place(P.painting("painting_big", P.BIG_PAINTING, P.PAINT_PAL), 79.0, 29.4, 18.3, west, anchor="origin")
    scene.place(P.painting("painting_small", ["cct", "ccp", "tcc", "pbc"], P.PAINT_PAL, border=0.5),
                79.0, 35.8, 56.9, west, anchor="origin")
    scene.place(P.wall_mask(), 79.0, 36.5, 75, west, anchor="origin")

    # --- floor clutter seen from the doorway
    cup = P.bucket("cup_empty", chips=False)
    scene.display(cup, mat_t(14, 2.9, 60) @ mat_r("y", -20) @ mat_r("x", 90) @ mat_t(-8, -4.8, -8))
    scene.place(P.bucket("bucket_striped", chips=False, striped=True), 15.4 - 8, -2, 39.2 - 8, anchor="origin")
    scene.place(P.color_mug("color_mug_floor", art_side="west"), 29 + 8.25, 0, 60.2 + 8.25, south, anchor="origin")
    scene.display(P.pizza_box(), mat_t(23, 0.02, 80.5) @ mat_r("y", 8) @ mat_t(-8, 0, -8))
    bits = [Solid("#c9c3b4"), Solid("#b8b2a4"), Solid("#d6d0c2")]
    scene.place(P.crumbs("heap_bits", bits, 16, (14, 9), 3), 36, 0, 61)
    scene.place(P.crumbs("rug_bits", bits, 12, (7, 6), 4, size=(0.9, 1.8)), 56, 0.5, 38)
    tray = Prop("snack_tray", collide=False, label="Snack Tray")
    tray.box(0, 0, 0, 6, 1.2, 5, M.WOOD_DK)
    tray.box(0.6, 1.2, 0.6, 5.4, 1.6, 4.4, Solid("#8aa05a"))
    tray.box(1.5, 1.6, 1.4, 3.2, 2.2, 3.0, Solid("#e4e0d2"))
    scene.place(tray, 49, 0.5, 17)
    scene.place(P.crumbs("crumb", [Solid("#d8b23a")], 1, (1, 1), 5, size=(0.8, 0.9)), 13, 0, 45)

    # --- hall: wooden rack with a yellow panel on the wall east of the opening
    rack = Prop("hall_rack", label="Hall Rack")
    z0 = LD + SOUTH_T
    rack.box(67.5, 14, z0, 68.7, 56, z0 + 1.2, M.WOOD_DK)
    for y in (14, 26.5, 40, 53):
        rack.box(67.5, y, z0, HALL_E, y + 1.4, z0 + 1.2, M.WOOD_DK)
    rack.box(68.7, 15.4, z0, HALL_E, 56, z0 + 0.6, Solid("#e2aa1c"))
    scene.place(rack, anchor="origin")


def poses(scene):
    actor = Actor(seated=True)
    bucket = P.bucket()
    flakes = P.bucket_filling(bucket)
    lap = mat_t(-0.66, 9.86, -1.94) @ mat_s(1.11, 0.84, 1.11) @ mat_t(-8, 0, -8)
    # Frame 3: the wrist and rim outlines constrain the arms independently of the head.
    actor.pose(scene, "sit3", (36.99, 0, 31.09), yaw=-90, hip=9.94,
               body=(37.9, 7.5, -2.2), head=(-39.7, -11.0, 10.8), neck_offset=(0.22, 0.36, -1.43),
               arm_r=(33.4, 8.7, -4.6), fore_r=(-87.3, 8.7, 0.3),
               arm_l=(8.2, 1.6, 6.6), fore_l=(5.3, -32.8, 11.0),
               leg_r=(88, 0, 10), leg_l=(88, 0, -10), shin_r=(-88, 0, 0), shin_l=(-88, 0, 0),
               bright=(15, 0))
    # The bucket stays between the thighs while the hands move above the cushion.
    close = mat_t(36.06, 0, 32.36) @ mat_r("y", -90) @ lap
    for prop, local in [(bucket, mat_s(1)), *flakes]:
        scene.display(prop, close @ local, group="sit3", bright=(15, 0))
    # In the doorway profile the near forearm is up and the bucket tips out past the elbow.
    actor.pose(scene, "sit4", (38.81, 0, 29.19), yaw=-83.2, hip=7.51,
               body=(-12.1, -3.9, 5.7), head=(-1.7, 5.1, 17.6),
               arm_r=(55.8, -9.8, 10.1), fore_r=(88.6, -2.1, 0.3), arm_l=(28, -6, -10), fore_l=(51, -9, -8),
               leg_r=(91, 0, 9), leg_l=(91, 0, -9), shin_r=(-76, 0, 0), shin_l=(-78, 0, 0),
               bright=(14, 2))
    carried = (mat_t(45.74, 9, 36.07) @ mat_r("y", -60.4) @ mat_r("x", -12.9)
               @ mat_s(1.07, 0.9, 1.07) @ mat_t(-8, 0, -8))
    for prop, local in [(bucket, mat_s(1)), *flakes]:
        scene.display(prop, carried @ local, group="sit4", bright=(15, 2))
    # Frame 2: the rear of the head fills the right third, with one glasses temple in profile.
    actor.pose(scene, "sit2", (38.5, 0, 37.45), yaw=-116.1, hip=8.42,
               body=(-38.1, 4.2, 0.7), head=(32.4, 26, 14.2), neck_offset=(-0.49, 1.68, -1.01),
               arm_r=(22, 0, 4), fore_r=(30, 0, -10), arm_l=(54.1, -19.1, -21.8), fore_l=(30, 0, 0),
               leg_r=(88, 0, 10), leg_l=(88, 0, -10), shin_r=(-90, 0, 0), shin_l=(-90, 0, 0),
               bright=(12, 2))


def cameras(scene):
    # Values come from tools/fitcam.py (landmarks) and tools/vp.py (vanishing points).
    bedroom.camera(scene)
    scene.camera("frame4", (60.34, 20.05, 113.94), 162.32, 1.16, f=789, size=(1311, 732), gamma=0.0,
                 pre=["function kwt:pose/sit4"], **TV_KEY)
    scene.camera("frame3", (51.3, 19.6, 32.1), 89.55, 1.89, f=502.2, size=(1261, 711), gamma=0.0,
                 pre=["function kwt:pose/sit3"], **TV_KEY)
    scene.camera("frame2", (26.98, 20.87, 22.95), -72.38, 0.74, f=944, size=(1183, 721), gamma=0.0,
                 pre=["function kwt:pose/sit2"], **TV_KEY)


def build():
    scene = Scene(ORIGIN, turns=M.SCENE_TURNS)
    for prop in shell():
        scene.place(prop, anchor="origin")
    living_room(scene)
    bedroom.place(scene)
    poses(scene)
    scene.light(64, 20, 36, 12)  # TV glow over the rug
    scene.light(18, 20, 42, 9)  # bounced light along the cabinet fronts
    cameras(scene)
    scene.commands["build"].append("function kwt:pose/sit3")
    return scene
