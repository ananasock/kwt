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
    palette = dict(c=A.CREAM, l=A.CREAM_DK, r=A.RED, n=A.NAVY, m=(24, 32, 47), w=A.WHITE)
    actor.body.boxes[0].faces["south"].mat = pix(back, palette)
    side = ["cccc", "cccc", "rrrr", "nwnn", "nnmn", "wmnn",
            "nnwn", "mnmn", "rrrr", "cccc", "cclc", "cccc"]
    for face in ("east", "west"):
        actor.body.boxes[0].faces[face].mat = pix(side, palette)

    actor.head.name = "standing_head"
    hair = ["mmmhmmmh", "mhmhmhhm", "hmlhhmlh", "mmhhmhhh",
            "mmmmmlmm", "dmmdmmdm", "dddddmds", "ddddddss"]
    palette = dict(m=(70, 48, 26), h=(79, 54, 29), l=(86, 61, 35), d=(43, 28, 13), s=A.SKIN_DK)
    actor.head.boxes[0].faces["east"].mat = pix(hair, palette)
    actor.head.boxes[0].faces["south"].mat = pix([row.replace("s", "d") for row in hair], palette)
    # From this side the glasses have a low, two-pixel temple in front of the ear.
    for i in range(1, len(actor.head.boxes)):
        box = actor.head.boxes[i].moved((0, -1.6, 0))
        if box.b[2] > 9:
            box.b[2] = 5.95
        actor.head.boxes[i] = box

    for part in vars(actor).values():
        part.name = "bedroom_" + part.name
        scale = np.array([1.18, 1.32, 1.68] if part is actor.head else [0.83, 1.03, 1.42])
        for box in part.boxes:
            for face in box.faces.values():
                if isinstance(face.mat, Img):
                    pixels = np.asarray(face.mat.image.convert("RGB"))
                    face.mat = Img(Image.fromarray(np.clip(pixels * scale, 0, 255).astype(np.uint8)))
                elif isinstance(face.mat, Solid):
                    face.mat = Solid(np.clip(np.array(face.mat.color) * scale, 0, 255))

    actor.pose(scene, "stand", (ox + 44.75, 0, oz + 29.84), yaw=-24.6, hip=11.16,
               body=(-2.7, 0, -0.15), head=(6, -42.5, 2.5), neck_offset=(-0.78, 0.49, -1.7),
               arm_r=(-0.6, 14.5, 12.3), fore_r=(-20.2, 7.4, 9),
               arm_l=(3, 25, -31.2), fore_l=(-15.3, 21.2, 21.2),
               leg_r=(22, 0, 2), leg_l=(-24, 0, -3), bright=(9, 1))
