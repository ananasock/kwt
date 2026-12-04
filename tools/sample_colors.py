#!/usr/bin/env python3
"""Print median colours of named regions in the reference frames (used to pick prop albedos)."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
REGIONS = {
    "frame4_doorway_wide.png": {
        "fridge side": (200, 300, 250, 500), "hall wall left": (60, 200, 150, 500), "wall right": (900, 200, 1150, 500),
        "floor wood": (420, 660, 620, 720), "kitchen tile": (360, 520, 420, 540), "ceiling slat": (560, 20, 700, 80),
        "beam far": (520, 112, 800, 128), "header": (560, 140, 800, 150), "blinds": (560, 170, 680, 280),
        "sofa back": (530, 400, 550, 540), "rug yellow": (790, 590, 850, 620), "heap": (600, 470, 700, 560),
        "upper cab": (300, 130, 370, 200), "lower cab": (300, 410, 340, 470), "counter": (300, 386, 460, 392),
        "yellow thing": (1255, 100, 1295, 450), "wood strip": (1212, 120, 1240, 280), "pizza box": (100, 670, 300, 720),
        "cup red": (300, 520, 330, 560), "bucket red": (770, 405, 788, 435), "backsplash": (300, 280, 340, 330),
    },
    "frame3_sofa_bucket_closeup.png": {
        "skin cheek": (520, 300, 720, 320), "lens": (530, 240, 580, 285), "hair": (540, 70, 720, 150),
        "cream sleeve": (420, 520, 500, 600), "red stripe": (430, 385, 510, 400), "navy": (410, 440, 440, 480),
        "bucket white": (620, 520, 690, 640), "bucket red": (560, 530, 600, 630), "chips": (560, 430, 760, 470),
        "sofa back": (880, 420, 1120, 540), "sofa top": (880, 350, 1080, 372), "heap left": (40, 580, 250, 690),
        "fridge": (110, 250, 220, 500), "upper cab": (340, 100, 500, 180), "backsplash": (340, 250, 500, 330),
        "blinds": (1000, 100, 1240, 300), "pants": (480, 640, 580, 700), "hand": (760, 600, 850, 650),
        "shelf wood": (80, 148, 300, 158),
    },
    "frame2_tv_over_shoulder.png": {
        "wall": (220, 200, 300, 320), "wall right": (900, 20, 1050, 60), "tv stand top": (420, 475, 700, 488),
        "tv stand front": (300, 615, 650, 640), "plant leaf": (20, 400, 160, 560), "pot": (10, 640, 120, 710),
        "lava body": (255, 360, 300, 560), "figurine": (435, 450, 478, 485), "book": (500, 560, 610, 590),
        "tv screen": (350, 160, 760, 420), "tv glow figure": (410, 220, 500, 340), "painting": (10, 10, 190, 150),
        "purple": (360, 640, 430, 710), "hair": (850, 120, 1150, 400),
    },
    "frame1_bedroom_back.png": {
        "wall far": (400, 110, 760, 140), "wall right": (1010, 110, 1200, 150), "curtain": (220, 150, 360, 400),
        "cornice": (300, 78, 900, 92), "ceiling": (600, 0, 850, 25), "beam": (300, 35, 900, 55),
        "floor": (790, 600, 1000, 640), "rug blue": (300, 640, 420, 700), "desk top": (1150, 455, 1270, 480),
        "desk side": (1140, 520, 1270, 600), "monitor": (940, 310, 1090, 380), "chair black": (800, 430, 890, 460),
        "chair orange": (898, 340, 910, 460), "white hood": (800, 310, 860, 370), "navy cloth": (830, 480, 940, 580),
        "heap white": (40, 560, 250, 700), "note": (1140, 190, 1210, 250), "hair back": (470, 160, 640, 330),
        "cream back": (450, 580, 620, 640), "window snow": (670, 190, 750, 270), "window dark": (450, 300, 600, 400),
        "shelf wood": (5, 120, 90, 135), "pants": (450, 670, 620, 720),
    },
}

for name, regions in REGIONS.items():
    if len(sys.argv) > 1 and sys.argv[1] not in name:
        continue
    im = np.asarray(Image.open(ROOT / "reference" / name).convert("RGB")).astype(float)
    print(name)
    for label, (x1, y1, x2, y2) in regions.items():
        px = im[y1:y2, x1:x2].reshape(-1, 3)
        med = np.median(px, axis=0)
        print(f"  {label:16s} {tuple(int(v) for v in med)}  lum {med.mean():5.1f}")
