from .actor import Actor
from .core import mat_t


def stand(scene, ox, oz):
    actor = Actor()
    group = "stand"
    actor.pose(
        scene,
        group,
        (ox + 45.8, 0.0, oz + 33.0),
        body=(-10.0, 0.0, 0.0),
        head=(0.0, -10.0, 0.0),
        arm_r=(0.0, 0.0, 14.0),
        fore_r=(0.0, 0.0, -4.0),
        arm_l=(0.0, 0.0, -14.0),
        fore_l=(0.0, 0.0, 4.0),
        bright=(13, 0),
    )

    # The reference sinks the head into the shoulders and shifts it slightly +x.
    displays = scene.displays[group]
    for index, (prop, matrix, anchor, light) in enumerate(displays):
        if prop is actor.head:
            displays[index] = (prop, mat_t(0.6, -1.5, 0.0) @ matrix, anchor, light)
            break
    else:
        raise RuntimeError("Actor pose did not add its head display")
