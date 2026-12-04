"""Bake lamp visibility in model space. The client samples it using the actual fragment depth."""
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image

from .core import mat_r, mat_t


@dataclass(frozen=True)
class Lamp:
    pos: tuple
    span: tuple  # two offsets spanning the emitter in model pixels
    reach: float
    colour: tuple


TV = Lamp((73, 26, 36), ((0, 4, 0), (0, 0, 8)), 48, (.54, .51, .40))
KITCHEN = Lamp((14, 40, 34), ((4, 0, 0), (0, 0, 5)), 35, (.31, .40, .43))
WINDOW = Lamp((156, 36, 84), ((11, 0, 0), (0, 5, 0)), 55, (.32, .45, .54))
DESK = Lamp((139, 42, 131), ((3, 0, 0), (0, 0, 5)), 45, (.31, .31, .26))
LIVING = ((-4, -3, -5), (84, 59, 135))
BEDROOM = ((94, -3, 72), (211, 63, 175))
# Pose, scene bounds, sources, ambient floor, focus distance (model px), aperture (px at 720p).
LOOKS = {
    "frame1": ("stand", BEDROOM, WINDOW, DESK, (.83, .86, .78), 32, 1.25),
    "frame2": ("sit2", LIVING, TV, KITCHEN, (.82, .78, .68), 51, 4.4),
    "frame3": ("sit3", LIVING, TV, KITCHEN, (.86, .89, .82), 17, 1.2),
    "frame4": ("sit4", LIVING, TV, KITCHEN, (.88, .95, .79), 78, .95),
}


def _stamp(volume, box, matrix):
    a, b = box.a, box.b
    m = matrix
    if box.rot is not None:
        axis, angle, centre = box.rot
        m = m @ mat_t(*centre) @ mat_r(axis, angle) @ mat_t(*-centre)
    rot = m[:3, :3]
    centre = rot @ ((a + b) / 2) + m[:3, 3]
    radius = abs(rot) @ ((b - a) / 2)
    lo = np.maximum(np.floor(centre - radius).astype(int), 0)
    hi = np.minimum(np.ceil(centre + radius).astype(int), volume.shape)
    if np.any(hi <= lo):
        return
    area = tuple(slice(i, j) for i, j in zip(lo, hi))
    grid = np.ogrid[area]
    if np.array_equal(rot, np.eye(3)):
        cover = 1
        for i, line in enumerate(grid):
            cover = cover * np.clip(np.minimum(line + 1, centre[i] + radius[i])
                                    - np.maximum(line, centre[i] - radius[i]), 0, 1)
    else:
        inv = np.linalg.inv(rot)
        half_voxel = abs(inv).sum(axis=1) * .5
        cover = 1
        for i in range(3):
            dist = abs(sum(inv[i, j] * (grid[j] + .5 - centre[j]) for j in range(3)))
            width = b[i] - a[i]
            cover = cover * np.clip((width / 2 + half_voxel[i] - dist) / (2 * half_voxel[i]),
                                    0, min(1, width / (2 * half_voxel[i])))
    np.maximum(volume[area], cover, out=volume[area])


def _props(volume, displays, offset, emissive=None):
    for prop, matrix, _, _ in displays:
        for box in prop.boxes:
            _stamp(volume, box, offset @ matrix)
            if emissive is not None and prop.name == "tv_picture":
                # The glass is thinner than a voxel. Include a sampling margin only in the emitter mask.
                expanded = box.moved(np.zeros(3))
                expanded.a -= 1.1
                expanded.b += 1.1
                _stamp(emissive, expanded, offset @ matrix)


def _tv_spill(shape, lo, visibility):
    # Upward/lateral bleed from the panel onto the plaster behind it, in model pixels.
    ix, iy, iz = np.ogrid[tuple(slice(n) for n in shape)]
    # The apartment is turned one quarter turn: world X is -scene Z and world Z is scene X.
    x = iz + lo[2] + .5
    y = iy + lo[1] + .5
    z = -ix - lo[0] - .5
    ey = np.maximum(np.maximum(16.4-y, y-31.3), 0)
    ez = np.maximum(np.maximum(25.2-z, z-50.0), 0)
    behind = np.exp(-((x-79.6)/3.0)**2)
    fringe = np.exp(-(ey/6.1)**2 - (ez/4.6)**2)
    # Both sides of the bezel receive the soft source; neighbouring surfaces still use visibility.
    return np.maximum(visibility, behind * fringe * .88)


def _visibility(occ, source):
    """Transmittance along rays to a point, sweeping from the light along the ray's major axis."""
    light = np.asarray(source) - .5
    result = np.ones_like(occ)
    for axis in range(3):
        density = np.swapaxes(occ, 0, axis)
        view = np.swapaxes(result, 0, axis)
        centre = light.copy()
        centre[[0, axis]] = centre[[axis, 0]]
        count, nu, nv = density.shape
        uc = np.arange(nu, dtype=np.float32) - centre[1]
        vc = np.arange(nv, dtype=np.float32) - centre[2]
        major = np.maximum(abs(uc[:, None]), abs(vc))
        start = int(np.clip(round(centre[0]), 0, count - 1))
        for step in (-1, 1):
            prev = np.ones((nu, nv), dtype=np.float32)
            for i in range(start + step, count if step > 0 else -1, step):
                dist = abs(i - centre[0])
                scale = max(0, 1 - 1 / dist)
                u = np.clip(centre[1] + scale * uc, 0, nu - 1)
                v = np.clip(centre[2] + scale * vc, 0, nv - 1)
                ui, vi = u.astype(int), v.astype(int)
                du, dv = (u - ui).astype(np.float32)[:, None], (v - vi).astype(np.float32)
                uj, vj = np.minimum(ui + 1, nu - 1), np.minimum(vi + 1, nv - 1)
                sample = ((1-du) * ((1-dv) * prev[ui[:, None], vi] + dv * prev[ui[:, None], vj])
                          + du * ((1-dv) * prev[uj[:, None], vi] + dv * prev[uj[:, None], vj]))
                np.copyto(view[i], sample, where=major <= dist)
                prev = sample * (1 - density[i])
    return result


def _openness(occ):
    blur = occ
    for axis in range(3):
        v = np.swapaxes(blur, 0, axis)
        pad = np.pad(v, ((4, 4), (0, 0), (0, 0)), mode="edge")
        accum = np.concatenate((np.zeros_like(pad[:1]), np.cumsum(pad, axis=0)))
        blur = np.swapaxes((accum[9:] - accum[:-9]) / 9, 0, axis)
    return np.clip(1 - blur, 0, 1)


def bake(scene, assets):
    folder = Path(assets) / "textures/look"
    folder.mkdir(parents=True, exist_ok=True)
    static = {}
    for shot in scene.shots:
        group, bounds, key, fill, ambient, focus, aperture = LOOKS[shot["name"]]
        corners = np.rint([scene.turn_point(p) for p in bounds]).astype(int)
        lo, hi = corners.min(axis=0), corners.max(axis=0)
        offset = mat_t(*-lo)
        if bounds not in static:
            base = np.zeros(hi - lo, dtype=np.float32)
            emissive = np.zeros_like(base)
            for cell, pieces in scene.cells.items():
                matrix = mat_t(*(np.array(cell) * 16 - lo))
                for box, _ in pieces:
                    _stamp(base, box, matrix)
            _props(base, scene.displays["build"], offset, emissive)
            static[bounds] = base, emissive
        base, emissive = static[bounds]
        occ = base.copy()
        _props(occ, scene.displays[group], offset)
        channels = []
        sources = []
        for lamp in (key, fill):
            centre = scene.turn_point(lamp.pos) - lo
            u, v = (scene.turn_point(delta) for delta in lamp.span)
            vis = sum(_visibility(occ, centre + a*u + b*v) for a, b in ((-.7, -.7), (.7, -.7), (-.7, .7), (.7, .7)))
            visibility = vis / 4
            if lamp is TV:
                visibility = _tv_spill(occ.shape, lo, visibility)
            channels.append(visibility)
            sources.append([*scene.world(lamp.pos), lamp.reach / 16])
        channels.extend((_openness(occ), emissive))
        field = np.uint8(np.rint(255 * np.stack(channels, axis=-1)))
        nx, ny, nz = occ.shape
        atlas = Image.new("RGBA", (nx * 8, nz * ((ny + 7) // 8)))
        for y in range(ny):
            atlas.paste(Image.fromarray(field[:, y].transpose(1, 0, 2)), ((y % 8) * nx, (y // 8) * nz))
        atlas.save(folder / (shot["name"] + ".png"), optimize=True)
        (folder / (shot["name"] + ".png.mcmeta")).write_text('{"texture":{"blur":true,"clamp":true}}\n')
        subject = [*scene.world((38, 17, 32)), 1.35] if group == "sit3" else [0, 0, 0, 0]
        shot["look"] = dict(origin=(scene.origin + lo / 16).tolist(), size=list(occ.shape), subject=subject,
                            key=sources[0], fill=sources[1], keyColour=key.colour, fillColour=fill.colour,
                            ambient=ambient, focus=focus / 16, aperture=aperture,
                            glow=.22 if shot["name"] == "frame2" else .035)
