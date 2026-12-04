"""The silhouette of the rear standing shot, including the turned cheek and glasses temple."""
import numpy as np
from PIL import Image

from . import actor as A
from .core import Img, Solid
from .props import pix


def stand(scene, ox, oz):
    actor = A.Actor()
    actor.body.name = "standing_sweater"
    back = ["cccccccc", "cccccccc", "crrrcrrr", "nwmmnnnn", "nnnmwnmn", "mnmnnwnn",
            "nnwnnnnm", "nmmnnnnn", "rrrrrrrr", "cccccclc", "lccccccc", "lccclccc"]
    palette = dict(c=A.CREAM, l=A.CREAM_DK, r=A.RED, n=(17, 25, 48), m=(30, 39, 58), w=A.WHITE)
    actor.body.boxes[0].faces["south"].mat = pix(back, palette)
    side = ["cccc", "cccc", "rrrr", "nwnn", "nnmn", "wmnn",
            "nnwn", "mnmn", "rrrr", "cccc", "cclc", "cccc"]
    for face in ("east", "west"):
        actor.body.boxes[0].faces[face].mat = pix(side, palette)

    actor.head.name = "standing_head"
    hair = ["mmmhmmmh", "mhmhmhhm", "hmlhhmlh", "mmhhmhhh",
            "mmmmmlmm", "hmmdmmdm", "ddmdmmds", "dmddddss"]
    palette = dict(m=(69, 48, 25), h=(82, 56, 29), l=(97, 67, 34), d=(48, 31, 15), s=A.SKIN_DK)
    for face in ("east", "south"):
        rows = [[palette['d' if c == 's' and face == 'south' else c] for c in row] for row in hair]
        gains = np.array((1.02, 1.14, 1.32, 1.22, 1.12, .98, .83, .77))[:, None, None]
        actor.head.boxes[0].faces[face].mat = Img(Image.fromarray(np.uint8(np.array(rows)*gains)))
    # The standing shot shows the hinges slightly lower on the cheek.
    for i in range(1, len(actor.head.boxes)):
        actor.head.boxes[i] = actor.head.boxes[i].moved((0, -0.6, 0))

    # The lower sleeve is plain knit; the reference has a cuff and exposed hand, not checkerboard wool.
    cuff = pix(["aaaa", "bbba", "bbba", "cccb", "cccb", "hhhs"],
               dict(a=(180,158,120), b=(184,163,127), c=(196,170,135), h=(222,172,120), s=(191,145,99)))
    for face in ("north", "south", "east", "west"):
        actor.lower_arm.boxes[0].faces[face].mat = cuff
    actor.lower_arm.boxes[0].faces["down"].mat = Solid((191, 143, 94))

    sleeve = ["cccc", "cccc", "rrrr", "nwmm", "mnnw", "wnmn", "rrrr", "cccc", "cccc", "cccc", "cccc", "hhhh"]
    pattern = dict(c=A.CREAM, r=A.RED, n=(17, 25, 48), m=(29, 37, 56), w=A.WHITE, h=A.SKIN)
    for face in ("north", "south", "east", "west"):
        actor.upper_arm.boxes[0].faces[face].mat = pix(sleeve[:6], pattern)
    for part in vars(actor).values():
        part.name = "bedroom_" + part.name
        if part is actor.head:
            scale = np.array((1.30, 1.40, 1.65))
        elif part is actor.body:
            scale = np.array((1.09, 1.30, 1.74))
        else:
            scale = np.array((.95, 1.05, 1.41))
        for box in part.boxes:
            for face in box.faces.values():
                if isinstance(face.mat, Img):
                    pixels = np.asarray(face.mat.image.convert("RGB"))
                    face.mat = Img(Image.fromarray(np.clip(pixels * scale, 0, 255).astype(np.uint8)))
                elif isinstance(face.mat, Solid):
                    face.mat = Solid(np.clip(np.array(face.mat.color) * scale, 0, 255))

    actor.pose(scene, "stand", (ox + 44.96, 0, oz + 29.95), yaw=-23, hip=11.25,
               body=(-1.9, 1.2, 0.3), head=(4.5, -46.7, 1.8), neck_offset=(-0.37, 0.29, -1.56),
               arm_r=(-14.1, 0.9, 14.5), fore_r=(-5.6, 12.9, 4.9),
               arm_l=(9, 22, -26.5), fore_l=(-27, 42, -6),
               leg_r=(22, 0, 2), leg_l=(-24, 0, -3), bright=(9, 1))
