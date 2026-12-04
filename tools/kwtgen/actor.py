"""The character: a classic player model split into limb props that are posed as block displays.

Every part is authored inside one 16 px cell, facing north (-z), with its joint pivot at a known
local point so that poses are plain joint rotations. Skin pixels are painted here from the frames.
"""
import numpy as np
from PIL import Image

from .core import Img, Prop, Solid, mat_r, mat_t

HAIR = (62, 38, 14)
HAIR_DK = (44, 26, 8)
HAIR_LT = (92, 60, 24)
SKIN = (232, 186, 122)
SKIN_LT = (240, 202, 146)
SKIN_DK = (204, 152, 96)
CREAM = (178, 156, 114)
CREAM_DK = (160, 138, 98)
RED = (88, 24, 12)
NAVY = (12, 18, 38)
NAVY_DK = (7, 11, 26)
WHITE = (196, 176, 136)
COLLAR = (22, 22, 24)
PANTS = (26, 24, 20)
PANTS_LT = (44, 42, 38)
PANTS_DK = (13, 12, 10)
GLASS = (9, 9, 10)
LENS = (230, 200, 158)
LENS_DK = (204, 176, 138)


def img(rows):
    """rows: list of rows of RGB tuples -> Img material."""
    arr = np.array(rows, dtype=np.uint8)
    return Img(Image.fromarray(arr, "RGB"))


def hair_patch(w, h, seed):
    rng = np.random.default_rng(seed)
    pal = [HAIR, HAIR, HAIR_DK, HAIR_LT, HAIR, HAIR_DK]
    return [[pal[int(rng.integers(len(pal)))] for _ in range(w)] for _ in range(h)]


def head():
    p = Prop("actor_head", hidden=True, collide=False, label="Actor Head")
    top = hair_patch(8, 8, 11)
    back = hair_patch(8, 8, 12)
    left = hair_patch(8, 8, 13)
    right = hair_patch(8, 8, 14)
    # Sideburn area: skin toward the face on the lower rows (frame 2 shows cheek and ear).
    # Seen from outside, the west face runs front-to-back left to right, the east face the reverse.
    for r in (5, 6, 7):
        left[r][0] = left[r][1] = SKIN_DK
        right[r][7] = right[r][6] = SKIN_DK
    front = hair_patch(8, 4, 15)
    front[3][2] = SKIN_LT
    front.append([SKIN] * 8)  # behind the glasses bar
    front.append([SKIN, SKIN, SKIN, SKIN_DK, SKIN_DK, SKIN, SKIN, SKIN])
    front.append([SKIN, SKIN, SKIN, SKIN_LT, SKIN_LT, SKIN, SKIN, SKIN])
    front.append([SKIN, SKIN_LT, SKIN_LT, SKIN_LT, SKIN_LT, SKIN_LT, SKIN_LT, SKIN])
    p.box(4, 4, 4, 12, 12, 12, north=img(front), south=img(back), east=img(right), west=img(left),
          up=img(top), down=Solid(SKIN_DK))
    g, lens, lens_dk = Solid(GLASS), Solid(LENS), Solid(LENS_DK)
    z0, z1 = 3.3, 4.0
    # Browline glasses: two top bars, a low bridge, pale lenses, temples along the head.
    p.box(8.9, 7, z0, 12.6, 8.1, z1, g)
    p.box(3.4, 7, z0, 7.1, 8.1, z1, g)
    p.box(7.0, 6, z0, 9.0, 7.1, z1, g)
    p.box(9.0, 5, 3.5, 11.2, 7, z1, lens, skip=("south",))
    p.box(4.8, 5, 3.5, 7.0, 7, z1, lens, skip=("south",))
    p.box(9.0, 6.1, 3.45, 9.9, 7, 3.5, lens_dk, skip=("south",))
    p.box(6.1, 6.1, 3.45, 7.0, 7, 3.5, lens_dk, skip=("south",))
    p.box(12, 7, z1, 12.6, 8.1, 9.5, g)
    p.box(3.4, 7, z1, 4, 8.1, 9.5, g)
    return p


def sweater_rows(w, pattern):
    """Rows 0..11 from the shoulder: cream, red stripe, navy band with white pixels, red, cream."""
    rows = []
    for r in range(12):
        if r in (0, 1):
            rows.append([CREAM] * w)
        elif r in (2, 7):
            rows.append([RED] * w)
        elif 3 <= r <= 6:
            rows.append([WHITE if (c, r) in pattern else (NAVY if (c + r) % 3 else NAVY_DK) for c in range(w)])
        else:
            rows.append([CREAM if (c + r) % 4 else CREAM_DK for c in range(w)])
    return rows


def body():
    p = Prop("actor_body", hidden=True, collide=False, label="Actor Body")
    front_pat = {(1, 3), (5, 3), (3, 4), (7, 4), (0, 5), (4, 5), (2, 6), (6, 6)}
    back_pat = {(1, 3), (6, 3), (3, 4), (5, 5), (1, 5), (4, 6), (7, 6)}
    front = sweater_rows(8, front_pat)
    front[0] = [CREAM, CREAM, COLLAR, SKIN, SKIN, COLLAR, CREAM, CREAM]
    front[1] = [CREAM, CREAM, CREAM, COLLAR, COLLAR, CREAM, CREAM, CREAM]
    back = sweater_rows(8, back_pat)
    back[2][4] = WHITE
    side = sweater_rows(4, {(1, 3), (3, 4), (0, 5), (2, 6)})
    p.box(4, 2, 6, 12, 14, 10, north=img(front), south=img(back), east=img(side), west=img(side),
          up=Solid(CREAM), down=Solid(CREAM_DK))
    return p


def arm_rows():
    rows = []
    for r in range(12):
        if r in (0, 1):
            rows.append([CREAM] * 4)
        elif r in (2, 6):
            rows.append([RED] * 4)
        elif 3 <= r <= 5:
            rows.append([WHITE if (c + r) % 2 else NAVY for c in range(4)])
        elif r == 11:
            rows.append([SKIN] * 4)
        else:
            rows.append([CREAM if (c + r) % 3 else CREAM_DK for c in range(4)])
    return rows


def limb(name, rows, top, bottom, lo, hi):
    """4 px square limb segment showing texture rows lo..hi (row 0 is the top of the full limb).
    The full limb spans y 14 (top) down to 2, so upper segments end and lower ones start at y=8."""
    p = Prop(name, hidden=True, collide=False, label=name.replace("_", " ").title())
    part = img(rows[lo:hi])
    p.box(6, 14 - hi, 6, 10, 14 - lo, 10, north=part, south=part, east=part, west=part,
          up=Solid(top), down=Solid(bottom))
    return p


def leg_rows():
    rng = np.random.default_rng(31)
    rows = []
    for r in range(12):
        row = []
        for c in range(4):
            v = (c + r) % 2
            row.append(PANTS_LT if v and rng.random() < 0.55 else (PANTS_DK if not v and rng.random() < 0.35 else PANTS))
        rows.append(row)
    rows[11] = [PANTS_DK] * 4
    return rows


class Actor:
    """Poseable figure. Root: feet centre on the ground, facing -z; yaw > 0 turns to its left."""

    def __init__(self):
        arm, leg = arm_rows(), leg_rows()
        self.head = head()
        self.body = body()
        # Upper segments hang from y=14 down to 8, lower segments from 8 down to 2.
        self.upper_arm = limb("actor_upper_arm", arm, CREAM, CREAM_DK, 0, 6)
        self.lower_arm = limb("actor_lower_arm", arm, CREAM_DK, SKIN, 6, 12)
        self.upper_leg = limb("actor_upper_leg", leg, PANTS, PANTS, 0, 6)
        self.lower_leg = limb("actor_lower_leg", leg, PANTS, PANTS_DK, 6, 12)

    @staticmethod
    def rot(pitch=0, yaw=0, roll=0):
        return mat_r("y", yaw) @ mat_r("x", pitch) @ mat_r("z", roll)

    def pose(self, scene, group, pos, yaw=0, *, body=(0, 0, 0), head=(0, 0, 0), arm_r=(0, 0, 0), arm_l=(0, 0, 0),
             fore_r=(0, 0, 0), fore_l=(0, 0, 0), leg_r=(0, 0, 0), leg_l=(0, 0, 0), shin_r=(0, 0, 0),
             shin_l=(0, 0, 0), hip=12.0, extras=(), bright=False, neck_offset=(0, 0, 0)):
        """Angles are (pitch, yaw, roll) in degrees; pitch > 0 swings a limb forward, roll > 0
        swings toward the figure's right. `hip` is the hip height above `pos`. `extras` are
        (prop, attach, matrix) with attach in {"root", "body", "hand_r", "hand_l"}."""
        root = mat_t(*pos) @ mat_r("y", yaw)
        hips = root @ mat_t(0, hip, 0)
        torso = hips @ self.rot(*body)
        anchor = (torso @ np.array([0, 6, 0, 1.0]))[:3]

        def show(prop, m):
            scene.display(prop, m, group=group, anchor=anchor, bright=bright)

        show(self.body, torso @ mat_t(-8, -2, -8))
        dx, dy, dz = neck_offset
        neck = torso @ mat_t(dx, 12 + dy, dz) @ self.rot(*head)
        show(self.head, neck @ mat_t(-8, -4, -8))
        frames = {"root": root, "body": torso}
        for side, sx, up, fore in (("r", 1, arm_r, fore_r), ("l", -1, arm_l, fore_l)):
            shoulder = torso @ mat_t(6 * sx, 10, 0) @ self.rot(*up)
            show(self.upper_arm, shoulder @ mat_t(-8, -12, -8))  # shoulder joint 2 px below the top
            elbow = shoulder @ mat_t(0, -4, 0) @ self.rot(*fore)
            show(self.lower_arm, elbow @ mat_t(-8, -8, -8))
            frames["hand_" + side] = elbow @ mat_t(0, -6, 0)
        for sx, up, shin in ((1, leg_r, shin_r), (-1, leg_l, shin_l)):
            joint = hips @ mat_t(2 * sx, 0, 0) @ self.rot(*up)
            show(self.upper_leg, joint @ mat_t(-8, -14, -8))
            knee = joint @ mat_t(0, -6, 0) @ self.rot(*shin)
            show(self.lower_leg, knee @ mat_t(-8, -8, -8))
        for prop, attach, m in extras:
            scene.display(prop, frames[attach] @ m, group=group, anchor=anchor, bright=bright)
        return frames
