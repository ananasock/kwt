"""Pinhole camera in Minecraft conventions, used to relate reference-frame pixels to scene coordinates.

World axes: x east, y up, z south. Yaw 0 looks south (+z), 90 west, 180 north; positive pitch looks down.
"""
import math

import numpy as np


class Camera:
    def __init__(self, pos, yaw, pitch, fov=None, size=(1280, 720), f=None, roll=0):
        self.pos = np.array(pos, dtype=float)
        self.yaw = float(yaw)
        self.pitch = float(pitch)
        self.roll = float(roll)  # clockwise image rotation
        self.w, self.h = size
        self.cx, self.cy = self.w / 2, self.h / 2
        self.f = f if f is not None else (self.h / 2) / math.tan(math.radians(fov) / 2)

    @property
    def fov(self):
        """Vertical field of view in degrees (what Minecraft's FOV setting means)."""
        return 2 * math.degrees(math.atan(self.h / 2 / self.f))

    def axes(self):
        yw, pt = math.radians(self.yaw), math.radians(self.pitch)
        fwd = np.array([-math.sin(yw) * math.cos(pt), -math.sin(pt), math.cos(yw) * math.cos(pt)])
        right = np.array([-math.cos(yw), 0.0, -math.sin(yw)])
        up = np.cross(right, fwd)
        a = math.radians(self.roll)
        return math.cos(a) * right + math.sin(a) * up, math.cos(a) * up - math.sin(a) * right, fwd

    def project(self, p):
        """World point -> (u, v, depth). Depth <= 0 means behind the camera."""
        right, up, fwd = self.axes()
        d = np.asarray(p, dtype=float) - self.pos
        z = d @ fwd
        if abs(z) < 1e-9:
            z = 1e-9
        return self.cx + self.f * (d @ right) / z, self.cy - self.f * (d @ up) / z, z

    def ray(self, u, v):
        right, up, fwd = self.axes()
        d = fwd + right * (u - self.cx) / self.f - up * (v - self.cy) / self.f
        return d / np.linalg.norm(d)

    def hit_plane(self, u, v, axis, value):
        """Intersect the pixel ray with the plane world[axis] == value."""
        d = self.ray(u, v)
        t = (value - self.pos[axis]) / d[axis]
        return self.pos + t * d

    def as_shot(self, name, **extra):
        shot = {"name": name, "pos": [round(float(c), 4) for c in self.pos], "yaw": round(self.yaw, 3),
                "pitch": round(self.pitch, 3), "fov": round(self.fov, 3), "size": [self.w, self.h]}
        if self.roll:
            shot["roll"] = self.roll
        shot.update(extra)
        return shot
