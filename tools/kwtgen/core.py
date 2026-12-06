"""Scene compiler: pixel-precise boxes -> Minecraft block models, prop blocks, display entities, functions.

Units are model pixels (16 px = 1 block) in scene space: x east, y up, z south. Props are authored
with their front toward -z (north). Everything placed in the scene is cut along the world block grid;
each occupied cell becomes one generated block (cells shared by several props are merged).
"""
import hashlib
import json
import math
import shutil
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

FACES = ("north", "south", "west", "east", "down", "up")
# face -> (axis index, +1 if the face sits on the max side)
FACE_AXIS = {"west": (0, -1), "east": (0, 1), "down": (1, -1), "up": (1, 1), "north": (2, -1), "south": (2, 1)}
ROT_FACE = {"north": "east", "east": "south", "south": "west", "west": "north", "up": "up", "down": "down"}
EPS = 1e-6


def rgb(c):
    if isinstance(c, str):
        c = c.lstrip("#")
        return tuple(int(c[i:i + 2], 16) for i in range(0, len(c), 2))
    return tuple(int(v) for v in c)


# --------------------------------------------------------------------------- materials

class Mat:
    """Base class. `sprite(textures)` returns (sprite id, usable fraction u, usable fraction v)."""


class Solid(Mat):
    def __init__(self, color):
        self.color = rgb(color)

    def key(self):
        return ("solid", self.color)


class Tile(Mat):
    """World-locked tiling texture: the image covers 16x16 model px and repeats."""

    def __init__(self, image):
        self.image = image.convert("RGBA")
        self._key = hashlib.sha1(self.image.tobytes()).hexdigest()[:12]

    def key(self):
        return ("tile", self._key)


class Img(Mat):
    """Pixel art stretched over one face (upright as seen from outside; for up faces north is up)."""

    def __init__(self, image):
        self.image = image.convert("RGBA")
        self._key = hashlib.sha1(self.image.tobytes() + bytes(str(self.image.size), "ascii")).hexdigest()[:12]
        self._rot = {}

    def key(self):
        return ("img", self._key)

    def turned(self, quarter_turns_cw):
        k = quarter_turns_cw % 4
        if k == 0:
            return self
        if k not in self._rot:
            self._rot[k] = Img(self.image.rotate(-90 * k, expand=True))
        return self._rot[k]


def noise(color, amp=0.06, seed=0, size=16, grain=1):
    """Tile with per-texel brightness noise around `color` (amp is a fraction of full scale)."""
    rng = np.random.default_rng(seed)
    n = size // grain
    v = rng.uniform(-amp, amp, (n, n))
    v = np.kron(v, np.ones((grain, grain)))
    base = np.array(rgb(color)[:3], dtype=float)
    arr = np.clip(base[None, None, :] * (1 + v[:, :, None]), 0, 255).astype(np.uint8)
    return Tile(Image.fromarray(arr, "RGB"))


class Textures:
    def __init__(self):
        self.images = {}
        self._cache = {}

    def sprite(self, mat):
        k = mat.key()
        if k in self._cache:
            return self._cache[k]
        if isinstance(mat, Solid):
            c = mat.color
            name = "c_" + "".join(f"{v:02x}" for v in c)
            img = Image.new("RGBA", (16, 16), c if len(c) == 4 else c + (255,))
            res = (name, 1.0, 1.0)
        else:
            img = mat.image
            w, h = img.size
            sx = 16 // math.gcd(16, w)
            sy = 16 // math.gcd(16, h)
            s = sx * sy // math.gcd(sx, sy)
            if max(w, h) * s <= 512:
                img = img.resize((w * s, h * s), Image.NEAREST)
                fu = fv = 1.0
            else:
                # Too big to upscale: pad to a multiple of 16 with edge pixels and map a sub-rect.
                pw, ph = -(-w // 16) * 16, -(-h // 16) * 16
                arr = np.asarray(img)
                arr = np.pad(arr, ((0, ph - h), (0, pw - w), (0, 0)), mode="edge")
                img = Image.fromarray(arr, "RGBA")
                fu, fv = w / pw, h / ph
            name = ("t_" if isinstance(mat, Tile) else "i_") + k[1]
            res = (name, fu, fv)
        self.images[res[0]] = img
        self._cache[k] = res
        return res


# --------------------------------------------------------------------------- geometry

def face_rect(face, a, b):
    """(s1, t1, s2, t2) of a box face, s growing with texture u and t with texture v."""
    x1, y1, z1 = a
    x2, y2, z2 = b
    if face == "north":
        return -x2, -y2, -x1, -y1
    if face == "south":
        return x1, -y2, x2, -y1
    if face == "west":
        return z1, -y2, z2, -y1
    if face == "east":
        return -z2, -y2, -z1, -y1
    if face == "up":
        return x1, z1, x2, z2
    return x1, -z2, x2, -z1  # down


class Face:
    __slots__ = ("mat", "full")

    def __init__(self, mat, full=None):
        self.mat = mat
        self.full = full  # (a, b) of the whole face's box, for Img faces


class Box:
    __slots__ = ("a", "b", "faces", "rot", "shade")

    def __init__(self, a, b, faces, rot=None, shade=True):
        self.a = np.array(a, dtype=float)
        self.b = np.array(b, dtype=float)
        self.faces = faces
        self.rot = rot  # (axis, angle, origin) element rotation; such boxes are never cut
        self.shade = shade

    def moved(self, d):
        d = np.asarray(d, dtype=float)
        faces = {f: Face(fc.mat, None if fc.full is None else (fc.full[0] + d, fc.full[1] + d))
                 for f, fc in self.faces.items()}
        rot = None if self.rot is None else (self.rot[0], self.rot[1], np.asarray(self.rot[2]) + d)
        return Box(self.a + d, self.b + d, faces, rot, self.shade)

    def turned(self):
        """Quarter turn clockwise seen from above about the origin: (x, z) -> (-z, x)."""
        def tp(a, b):
            return np.array([-b[2], a[1], a[0]]), np.array([-a[2], b[1], b[0]])

        a, b = tp(self.a, self.b)
        faces = {}
        for f, fc in self.faces.items():
            mat = fc.mat
            if isinstance(mat, Img) and f in ("up", "down"):
                mat = mat.turned(1 if f == "up" else -1)
            faces[ROT_FACE[f]] = Face(mat, None if fc.full is None else tp(*fc.full))
        rot = None
        if self.rot is not None:
            axis, angle, o = self.rot
            o = np.array([-o[2], o[1], o[0]])
            if axis == "x":
                axis = "z"
            elif axis == "z":
                axis, angle = "x", -angle
            rot = (axis, angle, o)
        return Box(a, b, faces, rot, self.shade)


class Prop:
    def __init__(self, name, *, light=0, emissive=False, layer="cutout", collide=True, sound="wood",
                 solid=False, hidden=False, label=None):
        self.name = name
        self.light = light
        self.emissive = emissive
        self.layer = layer
        self.collide = collide
        self.sound = sound
        self.solid = solid
        self.hidden = hidden
        self.label = label or name.replace("_", " ").title()
        self.boxes = []

    def box(self, x1, y1, z1, x2, y2, z2, mat=None, *, skip=(), rot=None, shade=True, **per_face):
        """Add a cuboid. `mat` textures every face; north=..., up=... override single faces
        (None removes a face); skip=("down", ...) removes faces; rot=(axis, angle[, origin])."""
        a = np.array([min(x1, x2), min(y1, y2), min(z1, z2)], dtype=float)
        b = np.array([max(x1, x2), max(y1, y2), max(z1, z2)], dtype=float)
        faces = {}
        for f in FACES:
            m = per_face.get(f, mat)
            if f in skip or m is None:
                continue
            if isinstance(m, (str, tuple, list)):
                m = Solid(m)
            faces[f] = Face(m, (a.copy(), b.copy()) if isinstance(m, Img) else None)
        if rot is not None:
            axis, angle = rot[0], rot[1]
            origin = np.array(rot[2], dtype=float) if len(rot) > 2 else (a + b) / 2
            rot = (axis, float(angle), origin)
        self.boxes.append(Box(a, b, faces, rot, shade))
        return self

    def add(self, other, dx=0, dy=0, dz=0, turns=0):
        """Copy another prop's boxes in, turned and then moved."""
        for bx in other.boxes:
            for _ in range(turns % 4):
                bx = bx.turned()
            self.boxes.append(bx.moved((dx, dy, dz)))
        return self

    def bounds(self):
        a = np.min([bx.a for bx in self.boxes], axis=0)
        b = np.max([bx.b for bx in self.boxes], axis=0)
        return a, b

    def transformed(self, turns=0, offset=(0, 0, 0), anchor="min"):
        boxes = list(self.boxes)
        for _ in range(turns % 4):
            boxes = [bx.turned() for bx in boxes]
        if anchor == "min":
            lo = np.min([bx.a for bx in boxes], axis=0)
            boxes = [bx.moved(-lo) for bx in boxes]
        return [bx.moved(offset) for bx in boxes]


def clip_box(box, lo, hi):
    """Part of an axis-aligned box inside [lo, hi], in coordinates relative to lo; None if empty."""
    a = np.maximum(box.a, lo)
    b = np.minimum(box.b, hi)
    if np.any(b - a <= EPS):
        return None
    faces = {}
    for f, fc in box.faces.items():
        ax, side = FACE_AXIS[f]
        # Keep a face only where the piece still touches the original boundary.
        if side < 0 and abs(a[ax] - box.a[ax]) > EPS:
            continue
        if side > 0 and abs(b[ax] - box.b[ax]) > EPS:
            continue
        faces[f] = Face(fc.mat, None if fc.full is None else (fc.full[0] - lo, fc.full[1] - lo))
    return Box(a - lo, b - lo, faces, None, box.shade)


def drop_hidden_faces(boxes):
    """Remove faces that another box in the same cell completely covers."""
    plain = [bx for bx in boxes if bx.rot is None]
    for bx in plain:
        for f in list(bx.faces):
            ax, side = FACE_AXIS[f]
            pos = bx.b[ax] if side > 0 else bx.a[ax]
            o1, o2 = [i for i in range(3) if i != ax]
            for other in plain:
                if other is bx:
                    continue
                if side > 0:
                    touching = other.a[ax] <= pos + EPS and other.b[ax] > pos + EPS
                else:
                    touching = other.b[ax] >= pos - EPS and other.a[ax] < pos - EPS
                if not touching:
                    continue
                if (other.a[o1] <= bx.a[o1] + EPS and other.b[o1] >= bx.b[o1] - EPS
                        and other.a[o2] <= bx.a[o2] + EPS and other.b[o2] >= bx.b[o2] - EPS):
                    del bx.faces[f]
                    break
    return [bx for bx in boxes if bx.faces]


def r4(v):
    v = round(float(v), 4)
    return int(v) if v == int(v) else v


def face_uv(face, box, fc, textures):
    name, fu, fv = textures.sprite(fc.mat)
    if isinstance(fc.mat, Solid):
        return name, [0, 0, 16, 16]
    s1, t1, s2, t2 = face_rect(face, box.a, box.b)
    if isinstance(fc.mat, Tile):
        # World-locked: cell-local coordinates are already within one 16 px period.
        us, vs = math.floor(min(s1, s2) / 16 + EPS) * 16, math.floor(min(t1, t2) / 16 + EPS) * 16
        return name, [r4(s1 - us), r4(t1 - vs), r4(s2 - us), r4(t2 - vs)]
    S1, T1, S2, T2 = face_rect(face, *fc.full)
    w, h = (S2 - S1) or 1.0, (T2 - T1) or 1.0
    return name, [r4(16 * fu * (s1 - S1) / w), r4(16 * fv * (t1 - T1) / h),
                  r4(16 * fu * (s2 - S1) / w), r4(16 * fv * (t2 - T1) / h)]


def model_json(boxes, textures):
    tex_vars = {}
    elements = []
    for bx in boxes:
        faces = {}
        for f in FACES:
            if f not in bx.faces:
                continue
            name, uv = face_uv(f, bx, bx.faces[f], textures)
            var = tex_vars.setdefault(name, f"t{len(tex_vars)}")
            faces[f] = {"uv": uv, "texture": "#" + var}
            ax, side = FACE_AXIS[f]
            # Faces on the cell boundary can be culled by a solid neighbour, like vanilla blocks.
            if bx.rot is None and abs((bx.b[ax] - 16) if side > 0 else bx.a[ax]) < EPS:
                faces[f]["cullface"] = f
        el = {"from": [r4(v) for v in bx.a], "to": [r4(v) for v in bx.b], "faces": faces}
        if bx.rot is not None:
            axis, angle, origin = bx.rot
            el["rotation"] = {"origin": [r4(v) for v in origin], "axis": axis, "angle": r4(angle)}
        if not bx.shade:
            el["shade"] = False
        elements.append(el)
    tex = {var: f"kwt:block/{name}" for name, var in tex_vars.items()}
    if tex_vars:
        tex["particle"] = f"kwt:block/{next(iter(tex_vars))}"
    return {"parent": "minecraft:block/block", "textures": tex, "elements": elements}


# --------------------------------------------------------------------------- matrices

def mat_t(x, y, z):
    m = np.eye(4)
    m[:3, 3] = (x, y, z)
    return m


def mat_s(x, y=None, z=None):
    y = x if y is None else y
    z = x if z is None else z
    return np.diag([x, y, z, 1.0])


def mat_r(axis, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    m = np.eye(4)
    if axis == "x":
        m[1, 1], m[1, 2], m[2, 1], m[2, 2] = c, -s, s, c
    elif axis == "y":
        m[0, 0], m[0, 2], m[2, 0], m[2, 2] = c, s, -s, c
    else:
        m[0, 0], m[0, 1], m[1, 0], m[1, 1] = c, -s, s, c
    return m


# --------------------------------------------------------------------------- scene

class Scene:
    def __init__(self, origin=(0, 100, 0), turns=0):
        """`turns` clockwise quarter turns (seen from above) are applied to everything, so the
        scene can be authored in convenient axes and still face the world direction that Minecraft's
        fixed face shading lights best."""
        self.origin = np.array(origin, dtype=int)  # world block that holds scene px (0, 0, 0)
        self.turns = turns % 4
        self.R = mat_r("y", -90 * self.turns)
        self.cells = defaultdict(list)  # (bx, by, bz) -> [(Box, Prop)]
        self.lights = {}
        self.displays = defaultdict(list)  # group -> [(prop, 4x4 px matrix, anchor px)], world axes
        self.whole = {}
        self.meshes = {}
        self.spots = []
        self.shots = []
        self.commands = defaultdict(list)  # group -> raw commands
        self.textures = Textures()

    def turn_point(self, p):
        """Scene px -> world-axes px (still relative to the scene origin)."""
        return (self.R @ np.append(np.asarray(p, dtype=float), 1.0))[:3]

    # -- placement
    def place(self, prop, x=0, y=0, z=0, turns=0, anchor="min"):
        """Put a prop into the block grid. With anchor="min" (x, y, z) is where the minimum
        corner of the turned prop lands; with anchor="origin" it is where its local origin lands."""
        for bx in prop.transformed(turns, (x, y, z), anchor):
            for _ in range(self.turns):
                bx = bx.turned()
            if bx.rot is not None:
                cell = tuple(int(v) for v in np.floor((bx.a + bx.b) / 2 / 16))
                self.cells[cell].append((bx.moved(-np.array(cell) * 16.0), prop))
                continue
            lo = np.floor(bx.a / 16 + EPS).astype(int)
            hi = np.ceil(bx.b / 16 - EPS).astype(int)
            for cx in range(lo[0], hi[0]):
                for cy in range(lo[1], hi[1]):
                    for cz in range(lo[2], hi[2]):
                        o = np.array([cx, cy, cz]) * 16.0
                        piece = clip_box(bx, o, o + 16)
                        if piece is not None and piece.faces:
                            self.cells[(cx, cy, cz)].append((piece, prop))
        return self

    def light(self, x, y, z, level):
        """Invisible light source in the block cell containing scene px (x, y, z)."""
        p = self.turn_point((x, y, z))
        self.lights[tuple(int(v) for v in np.floor(p / 16 + EPS))] = int(level)
        return self

    def display(self, prop, matrix, group="build", anchor=None, bright=False):
        """Free-form copy of a whole prop as a block_display. `matrix` maps prop px to scene px.
        `bright` renders it at full light (screens)."""
        (self.meshes if hasattr(prop, "quads") else self.whole)[prop.name] = prop
        matrix = np.array(matrix, dtype=float)
        if anchor is None:
            a, b = prop.bounds()
            anchor = (matrix @ np.append((a + b) / 2, 1.0))[:3]
        self.displays[group].append((prop, self.R @ matrix, self.turn_point(anchor), bright))
        return self

    def spot(self, pos, direction, *, color=(1.0, 1.0, 1.0), intensity=40.0, range=10.0, inner=22.0, outer=42.0):
        """Shader spotlight (not Minecraft light): the client relights the rendered frame inside the
        cone. `pos` in scene px, `direction` in scene axes, `range` in blocks, cone half-angles in degrees."""
        d = self.R[:3, :3] @ np.asarray(direction, dtype=float)
        d /= np.linalg.norm(d)
        self.spots.append({"pos": [round(float(v), 4) for v in self.world(pos)],
                           "dir": [round(float(v), 4) for v in d], "color": list(color),
                           "intensity": intensity, "range": range, "inner": inner, "outer": outer})
        return self

    def camera(self, name, pos, yaw, pitch, *, fov=None, f=None, size=(1280, 720), **extra):
        """Register a shot from scene-space camera parameters (pos in scene px, Minecraft yaw
        relative to scene axes). Returns the world-space shot dict."""
        if fov is None:
            fov = 2 * math.degrees(math.atan(size[1] / 2 / f))
        w = self.world(pos)
        shot = {"name": name, "pos": [round(float(v), 4) for v in w], "yaw": round(yaw + 90 * self.turns, 3),
                "pitch": round(pitch, 3), "fov": round(fov, 3), "size": list(size)}
        shot.update(extra)
        self.shots.append(shot)
        return shot

    def world(self, p):
        """Scene px -> world block coordinates (float)."""
        return self.origin + self.turn_point(p) / 16

    # -- output
    def compile(self, out_dir):
        out = Path(out_dir)
        assets, data = out / "assets/kwt", out / "data/kwt"
        for d in (assets, data):
            if d.exists():
                shutil.rmtree(d)
        for sub in ("blockstates", "models/block", "models/item", "textures/block", "lang"):
            (assets / sub).mkdir(parents=True)
        (data / "functions/pose").mkdir(parents=True)

        defs, lang = {}, {"itemGroup.kwt.props": "KWT Scene"}

        def register(name_hint, boxes, props, hidden):
            model = model_json(boxes, self.textures)
            light = max(p.light for p in props)
            emissive = any(p.emissive for p in props)
            layer = "translucent" if any(p.layer == "translucent" for p in props) else "cutout"
            collide = any(p.collide for p in props)
            solid = bool(len(boxes) == 1 and len(props) == 1 and props[0].solid and boxes[0].rot is None
                         and np.all(boxes[0].a <= EPS) and np.all(boxes[0].b >= 16 - EPS))
            shape = [[r4(max(0, v)) for v in bx.a] + [r4(min(16, v)) for v in bx.b]
                     for bx in boxes if bx.rot is None and props_of[id(bx)].collide]
            if len(shape) > 10:
                lo = np.min([s[:3] for s in shape], axis=0)
                hi = np.max([s[3:] for s in shape], axis=0)
                shape = [[r4(v) for v in lo] + [r4(v) for v in hi]]
            payload = json.dumps([model, light, emissive, layer, collide, solid, shape], sort_keys=True)
            digest = hashlib.sha1(payload.encode()).hexdigest()
            if digest in defs:
                return defs[digest]["id"]
            block_id = f"{name_hint}_{digest[:6]}"
            defs[digest] = {"id": block_id, "light": light, "emissive": emissive, "solid": bool(solid),
                            "collide": collide, "hidden": hidden, "layer": "solid" if solid else layer,
                            "sound": props[0].sound, "shape": None if solid else shape}
            (assets / f"models/block/{block_id}.json").write_text(json.dumps(model, separators=(",", ":")))
            (assets / f"models/item/{block_id}.json").write_text(json.dumps({"parent": f"kwt:block/{block_id}"}))
            if solid:  # plain cube without a facing property
                variants = {"": {"model": f"kwt:block/{block_id}"}}
                solid_ids.add(block_id)
            else:
                variants = {f"facing={d}": ({"model": f"kwt:block/{block_id}"} | ({"y": 90 * i} if i else {}))
                            for i, d in enumerate(("north", "east", "south", "west"))}
            (assets / f"blockstates/{block_id}.json").write_text(json.dumps({"variants": variants}))
            lang[f"block.kwt.{block_id}"] = props[0].label if len(props) == 1 else "Scene Piece"
            return block_id

        props_of = {}
        placed = {}
        solid_ids = set()
        for cell in sorted(self.cells):
            items = self.cells[cell]
            boxes = [bx for bx, _ in items]
            for bx, p in items:
                props_of[id(bx)] = p
            props = list({id(p): p for _, p in items}.values())
            boxes = drop_hidden_faces(boxes)
            if not boxes:
                continue
            hint = props[0].name if len(props) == 1 else "mix"
            hidden = len(props) > 1 or all(p.hidden for p in props)
            placed[cell] = register(hint, boxes, props, hidden)

        whole_ids = {}
        for name, prop in self.whole.items():
            boxes = []
            for bx in prop.boxes:
                # Tiles repeat every 16 px, so tiled boxes are cut on that grid even in whole models.
                if bx.rot is None and any(isinstance(fc.mat, Tile) for fc in bx.faces.values()):
                    lo = np.floor(bx.a / 16 + EPS).astype(int)
                    hi = np.ceil(bx.b / 16 - EPS).astype(int)
                    for cx in range(lo[0], hi[0]):
                        for cy in range(lo[1], hi[1]):
                            for cz in range(lo[2], hi[2]):
                                o = np.array([cx, cy, cz]) * 16.0
                                piece = clip_box(bx, o, o + 16)
                                if piece is not None and piece.faces:
                                    boxes.append(piece.moved(o))
                else:
                    boxes.append(bx)
            lo = np.min([bx.a for bx in boxes], axis=0)
            hi = np.max([bx.b for bx in boxes], axis=0)
            if np.any(lo < -16 - EPS) or np.any(hi > 32 + EPS):
                raise ValueError(f"display prop {name} exceeds the -16..32 model range: {lo} {hi}")
            for bx in boxes:
                props_of[id(bx)] = prop
            whole_ids[name] = register(prop.name + "_whole", boxes, [prop], True)

        # Mesh props keep their triangles; client/MeshModel.java bakes assets/kwt/meshes/<name>.json.
        (assets / "meshes").mkdir()
        for name, mesh in self.meshes.items():
            block_id = whole_ids[name] = f"mesh_{name}"
            lo, hi = mesh.bounds()
            defs["mesh:" + name] = {"id": block_id, "light": 0, "emissive": False, "solid": False,
                                    "collide": False, "hidden": False, "layer": "cutout", "sound": mesh.sound,
                                    "shape": [[r4(max(0, v)) for v in lo] + [r4(min(16, v)) for v in hi]]}
            (assets / f"meshes/{name}.json").write_text(json.dumps(
                {"texture": f"kwt:block/{block_id}", "quads": mesh.quads()}, separators=(",", ":")))
            mesh.skin.save(assets / f"textures/block/{block_id}.png")
            variants = {f"facing={d}": ({"model": f"kwt:mesh/{name}"} | ({"y": 90 * i} if i else {}))
                        for i, d in enumerate(("north", "east", "south", "west"))}
            (assets / f"blockstates/{block_id}.json").write_text(json.dumps({"variants": variants}))
            lang[f"block.kwt.{block_id}"] = mesh.label

        for name, img in self.textures.images.items():
            img.save(assets / f"textures/block/{name}.png", optimize=True)
        (assets / "lang/en_us.json").write_text(json.dumps(lang, indent=1, sort_keys=True))

        def pos(cell):
            w = self.origin + np.array(cell)
            return f"{w[0]} {w[1]} {w[2]}"

        def summon(prop, matrix, anchor, bright):
            p = self.origin + anchor / 16
            # block units relative to the entity: T(origin - p) * S(1/16) * M * S(16)
            m = mat_t(*(self.origin - p)) @ mat_s(1 / 16) @ matrix @ mat_s(16)
            flat = ",".join(f"{v:.5f}f" for v in m.flatten())
            extra = ",brightness:{sky:15,block:15}" if bright else ""
            return (f"summon minecraft:block_display {p[0]:.4f} {p[1]:.4f} {p[2]:.4f} "
                    f"{{Tags:[\"kwt\",\"kwt_%s\"],block_state:{{Name:\"kwt:{whole_ids[prop.name]}\","
                    f"Properties:{{facing:\"north\"}}}},transformation:[{flat}]{extra}}}")

        lights = {}
        for cell, level in self.lights.items():
            # A light needs a free cell: fall back to the nearest empty neighbour.
            options = [cell] + [tuple(np.add(cell, d)) for d in
                                ((0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 2, 0))]
            free = next((c for c in options if c not in placed and c not in lights), None)
            if free is None:
                print(f"warning: no free cell for light at {cell}")
            else:
                lights[free] = level

        cells = list(placed) + list(lights)
        lo, hi = np.min(cells, axis=0), np.max(cells, axis=0)
        w_lo, w_hi = self.origin + lo, self.origin + hi
        load = f"forceload add {w_lo[0]} {w_lo[2]} {w_hi[0]} {w_hi[2]}"
        build = [load, "gamerule doDaylightCycle false", "gamerule doWeatherCycle false",
                 "gamerule doMobSpawning false", "gamerule randomTickSpeed 0", "time set 18000", "weather clear",
                 "kill @e[tag=kwt]"]
        clear = [load, "kill @e[tag=kwt]"]
        for y in range(int(lo[1]), int(hi[1]) + 1):  # one layer per command keeps under the fill limit
            clear.append(f"fill {pos((lo[0], y, lo[2]))} {pos((hi[0], y, hi[2]))} minecraft:air")
        build += self.commands.get("pre", [])
        for cell, block_id in placed.items():
            state = "" if block_id in solid_ids else "[facing=north]"
            build.append(f"setblock {pos(cell)} kwt:{block_id}{state}")
        for cell, level in lights.items():
            build.append(f"setblock {pos(cell)} minecraft:light[level={level}]")
        groups = [g for g in self.displays if g != "build"]
        for group, items in self.displays.items():
            lines = [summon(p, m, a, b) % group for p, m, a, b in items]
            if group == "build":
                build += lines
            else:
                head = [f"kill @e[tag=kwt_{g}]" for g in groups]
                (data / f"functions/pose/{group}.mcfunction").write_text("\n".join(head + lines) + "\n")
        build += self.commands.get("build", [])
        (data / "functions/build.mcfunction").write_text("\n".join(build) + "\n")
        (data / "functions/clear.mcfunction").write_text("\n".join(clear) + "\n")

        index = {"blocks": list(defs.values()), "shots": self.shots, "spots": self.spots}
        (out / "kwt_index.json").write_text(json.dumps(index, separators=(",", ":")))
        return {"blocks": len(defs), "cells": len(placed), "textures": len(self.textures.images),
                "displays": sum(len(v) for v in self.displays.values()), "build_commands": len(build)}
