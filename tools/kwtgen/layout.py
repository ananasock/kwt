"""The scene: rooms, prop placement, poses and camera shots.

All coordinates are scene px (16 px = 1 block). Origin: the living room's north-west inner corner on
the floor; x east, y up, z south. "North" is the window wall with the blinds, west the kitchen, east
the TV. The whole scene is turned when placed in the world (see SCENE_TURNS).
"""
from pathlib import Path
import numpy as np

from . import mats as M
from . import props as P
from .actor import Actor
from .core import Prop, Scene, Solid, mat_r, mat_t
from .mesh import Mesh

PROPS = Path(__file__).resolve().parents[2] / "props"


def aim(pos, direction):
    """Matrix that stands a mesh prop on its base centre at `pos` with its back (+z) along `direction`."""
    d = np.asarray(direction, dtype=float)
    d /= np.linalg.norm(d)
    u = np.array([0.0, 1.0, 0.0]) - d[1] * d
    u /= np.linalg.norm(u)
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2] = np.cross(u, d), u, d
    return mat_t(*pos) @ m @ mat_t(-8, 0, -8)


ORIGIN = (0, 100, 0)  # world block of the scene origin

# Living room interior, from the metrology of frames 2-4 (docs/SCENE.md).
LW, LD, H = 80, 75, 56
KITCHEN_D = 12
FRIDGE_Z = 63.6  # north face of the fridge; it fills the rest of the wall up to the south wall
# Hall south of the living room. Its west wall continues the edge of the kitchen floor strip.
HALL_W, HALL_E, HALL_S = 16, 76, 160
DOOR_E = 59  # east jamb of the opening between hall and living room
SOUTH_T = 16  # thickness of the wall between living room and hall

SOFA_X0, SOFA_Z0, SOFA_W = 27, 10, 39
SEAT_TOP, SEAT_FRONT = 10, SOFA_X0 + 18
HIPS = (38.0, 0.0, 31.8)  # seated character: hip joint above this floor point
HIP_Y = SEAT_TOP + 2.0
WIN = (14, 6, 78, 48)  # window opening behind the blinds: x1, y1, x2, y2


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
    wall.box(HALL_E, 0, LD + SOUTH_T, X1, H, Z1, M.WALL)  # hall east
    wall.box(HALL_W, 0, HALL_S, HALL_E, H, Z1, M.WALL)  # hall south
    return [wall, floor, kfloor, ceil]


def living_room(scene):
    east, south, west = 1, 2, 3  # quarter turns that make a prop face that way
    d = KITCHEN_D
    # --- kitchen along the west wall, units facing east
    for z, kind in ((0, "drawers"), (16, "drawers"), (32, "oven"), (48, "drawers")):
        scene.place(P.base_cabinet(kind), 0, 0, z, east)
    scene.place(P.counter(64), 0, 15, 0, east)
    scene.place(P.backsplash(64, 12.4), 0, 16, 0, east)
    scene.place(P.wall_cabinet(16, 13.4), 0, 28.5, 43, east)
    scene.place(P.wall_cabinet(12, 12, tray=True), 0, 29, 5, east)
    scene.place(P.hood(16, H - 28.4), 0, 28.4, 18, east)
    scene.place(P.cooktop(), 2, 16, 19, east)
    scene.place(P.counter_shelf(), 2, 16, 1, east)
    scene.place(P.dish_stack(), 2, 16, 48, east)
    scene.place(P.color_mug("color_mug"), 0, 16, 8.5, anchor="origin")
    scene.place(P.fridge(LD - FRIDGE_Z), 0, 0, FRIDGE_Z - 0.12)
    scene.place(P.fridge_rack(LD - FRIDGE_Z), 0, 32, FRIDGE_Z)
    scene.place(P.pendant_lamp(H - 42 - 6.4), 22 - 8, 42, 38 - 8, anchor="origin")

    # --- sofa facing east, blankets
    scene.place(P.sofa(SOFA_W), SOFA_X0, 0, SOFA_Z0, east)
    # Big heap draped around the sofa's south-east corner: on the seat, past the short arm and
    # down the south side to the floor. Grid origin (26, 36), 27 x 25 px.
    gx, gz, nx, nz = 26, 36, 27, 25
    support = np.array([[P.sofa_support(gz + j + 0.5 - SOFA_Z0, SEAT_FRONT - (gx + i + 0.5), SOFA_W)
                         for i in range(nx)] for j in range(nz)])
    scene.place(P.draped_heap("blanket_heap", nx, nz,
                              [(18, 11, 10, 12, 14.8, 2.0), (9, 17, 10, 7.5, 13.8, 2.2), (16, 20.5, 10, 4, 9.5, 3.0)],
                              support), gx, 0, gz, anchor="origin")
    scene.place(P.seat_heap(12, 12, [(6, 5, 6, 6, 5, 1.4), (8, 9, 4, 3, 3, 1.5)], "seat_heap_north"),
                34, SEAT_TOP, 13.5)
    scene.place(P.remote(), 41 - 8, 13, 40 - 8, anchor="origin")

    # --- imported mesh props: the phone leans screen-first on the sofa front, its back and the
    # flashlight LED on the camera island look across the rug toward the TV wall
    phone = Mesh(PROPS / "off_phone")
    beam = np.array([29.5, 9.0, 16.0])
    stand = aim((SEAT_FRONT + 1.6, 0, 24), beam)
    scene.display(phone, stand)
    scene.spot((stand @ (7.48, 2.95, 8.3, 1.0))[:3], beam, intensity=7.0)
    scene.display(Mesh(PROPS / "tea_cup", sound="stone"), mat_t(55, 0, 21) @ mat_r("y", 30) @ mat_t(-8, 0, -8))
    scene.place(P.throw_blanket(), 31, 14, 36, east, anchor="origin")
    scene.place(P.rug(28, 44), 47, 0, 13.5)

    # --- window wall
    scene.place(P.blinds(66, 46), 13, 2, 1, south)
    scene.place(P.header(68), 12, 48, 0, south)
    beams = Prop("beam", label="Ceiling Beam")
    beams.box(0, H - 4, 0, LW, H, 4, M.BEAM)
    beams.box(0, H - 4, 33, LW, H, 37, M.BEAM)
    scene.place(beams, anchor="origin")

    # --- TV wall, console facing west. Console-local x runs north from z=56.
    scene.place(P.tv_stand(), 74, 0, 56, west, anchor="origin")
    scene.place(P.tv_items(), 74, 0, 56, west, anchor="origin")
    scene.place(P.lava_lamp(), 77 - 8, 8.15, 22.2 - 8, anchor="origin")
    scene.place(P.tv(), 74, 13.8, 49, west, anchor="origin")
    scene.display(P.tv_picture(), mat_t(76.4, 16.0, 48.4) @ mat_r("y", 90), bright=True)
    scene.place(P.plant(), 71 - 8, 0, 10.8 - 8, anchor="origin")
    scene.place(P.plant_leaves(), 71 - 8, 7, 10.8 - 8, anchor="origin")
    scene.place(P.painting("painting_big", P.BIG_PAINTING, P.PAINT_PAL), 79.0, 29.4, 18.3, west, anchor="origin")
    scene.place(P.painting("painting_small", ["cct", "ccp", "tcc", "pbc"], P.PAINT_PAL, border=0.5),
                79.0, 33.7, 54.4, west, anchor="origin")
    scene.place(P.wall_mask(), 79.0, 34, 73, west, anchor="origin")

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
    actor = Actor()
    bucket = P.bucket()
    seat = dict(yaw=-90, hip=HIP_Y)
    # Frame 3: slouched far back (head above the sofa back), right hand resting on the seat,
    # left hand steadying the bucket that stands between the thighs.
    actor.pose(scene, "sit3", HIPS, **seat,
               body=(34, 0, 0), head=(-40, 0, -3),
               arm_r=(-19, 0, 4), fore_r=(0, 0, 0), arm_l=(8, 0, -3), fore_l=(12, -14, 0),
               leg_r=(88, 0, 10), leg_l=(88, 0, -10), shin_r=(-88, 0, 0), shin_l=(-88, 0, 0),
               extras=[(bucket, "root", mat_t(0, 9, -2.2) @ mat_t(-8, 0, -8))])
    # Frame 4: hunched over the bucket, left hand at the mouth.
    actor.pose(scene, "sit4", HIPS, **seat,
               body=(-28, 0, 0), head=(-30, 0, 0),
               arm_r=(30, 0, 5), fore_r=(40, 10, 0), arm_l=(60, 0, -10), fore_l=(100, 0, 0),
               leg_r=(88, 0, 8), leg_l=(88, 0, -8), shin_r=(-90, 0, 0), shin_l=(-90, 0, 0),
               extras=[(bucket, "root", mat_t(0, HIP_Y, -4.5) @ mat_t(-8, 0, -8))])
    # Frame 2: watching the TV.
    actor.pose(scene, "sit2", HIPS, **seat,
               body=(8, 0, 0), head=(-4, 0, 0),
               arm_r=(15, 0, 8), fore_r=(50, 20, 0), arm_l=(15, 0, -8), fore_l=(50, -20, 0),
               leg_r=(88, 0, 10), leg_l=(88, 0, -10), shin_r=(-90, 0, 0), shin_l=(-90, 0, 0),
               extras=[(bucket, "root", mat_t(0, HIP_Y, -4.5) @ mat_t(-8, 0, -8))])


def cameras(scene):
    # Values come from tools/fitcam.py (landmarks) and tools/vp.py (vanishing points).
    scene.camera("frame4", (60.34, 20.05, 113.94), 162.32, 1.16, f=789, size=(1311, 732), gamma=0.0,
                 pre=["function kwt:pose/sit4"])
    scene.camera("frame3", (51.3, 19.6, 32.1), 89.55, 1.89, f=502.2, size=(1261, 711), gamma=0.0,
                 pre=["function kwt:pose/sit3"])
    scene.camera("frame2", (24.7, 23.4, 19.2), -70.0, 3.9, f=1012, size=(1183, 721), gamma=0.0,
                 pre=["function kwt:pose/sit2"])
    # Close-ups that check the phone mesh, its LED glare and the lit side of the room.
    scene.camera("phone", (60, 7, 18), 65.9, 18.8, fov=45, gamma=0.0, pre=["function kwt:pose/sit2"])
    scene.camera("beam", (40, 30, 2), -35.0, 25.0, fov=75, gamma=0.0, pre=["function kwt:pose/sit2"])


def build():
    scene = Scene(ORIGIN, turns=M.SCENE_TURNS)
    for prop in shell():
        scene.place(prop, anchor="origin")
    living_room(scene)
    poses(scene)
    scene.light(60, 22, 36, 14)  # TV glow over the rug
    scene.light(47, 24, 32, 15)
    cameras(scene)
    scene.commands["build"].append("function kwt:pose/sit3")
    return scene
