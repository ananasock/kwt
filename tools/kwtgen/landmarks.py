"""Landmarks for tools/fitcam.py: scene points (px, layout.py axes) paired with reference pixels.

Each entry: (name, (x, y, z), (u, v)[, weight]); u or v may be None when only one is readable.
`start` is (x, y, z, yaw, pitch, f).
"""

LANDMARKS = {
    "frame3": {
        "size": (1261, 711),
        "start": (52.5, 19.2, 31.0, 92.0, 0.9, 529.0),
        "points": [
            ("fridge NE top", (11, 32, 64.6), (231, 180)),
            ("fridge SE top", (11, 32, 74), (100, 180)),
            ("fridge NW top (wall)", (0, 32, 64), (333, 218)),
            ("cab A bottom south", (7, 28.5, 59), (325, 240)),
            ("cab A bottom north", (7, 28.5, 43), (510, 240)),
            ("cab A top south", (7, 41.9, 59), (325, 85)),
            ("cab B bottom south", (7, 29, 17), (810, 230)),
            ("cab B bottom north", (7, 29, 5), (945, 230)),
            ("cab B top south", (7, 41, 17), (810, 95)),
            ("sofa back top S", (31, 19.3, 45.5), (290, 345)),
            ("sofa back top N", (31, 19.3, 13.5), (1100, 345)),
            ("sofa arm S outer", (31, 18, 49), (230, 380)),
            ("sofa arm N outer", (31, 18, 10), (1180, 380)),
        ],
    },
    "frame4": {
        "size": (1311, 732),
        "start": (60.2, 19.9, 113.6, 162.32, 1.16, 789.0),
        "points": [
            ("fridge NE top", (11, 32, 64.6), (265, 197)),
            ("fridge NE bottom", (11, 0, 64.6), (265, 602)),
            ("hall wall corner base", (16, 0, 74), (180, 654)),
            ("hall wall corner", (16, 30, 74), (180, None)),
            ("sofa SW base", (27, 0, 49), (527, 568)),
            ("sofa back top S", (27, 19.3, 49), (527, 357)),
            ("east jamb", (59, 30, 90), (860, None)),
            ("header top W", (14, 54, 2.5), (None, 143), 0.5),
            ("header top E", (62, 54, 2.5), (None, 108), 0.5),
        ],
    },
}
