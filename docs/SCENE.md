# How the scene was measured

The four frames in `reference/` are the only source. This file records how the geometry and the
cameras were derived from them, so the numbers in `tools/kwtgen/layout.py` can be checked or redone.

## Units and axes

- Everything is in **model pixels**: 16 px = 1 block. The character is a standard player model
  (head 8 px), and it fixes the scale: the fridge is 32 px tall, the counter 16 px, the room 56 px.
  Surface detail is finer than vanilla textures at that scale (floor boards ~2.3 px wide, ceiling
  slats ~2.7 px apart, blind slats ~2 px apart), so walls, floor and ceiling are custom blocks too.
- Scene axes: origin at the living room's north-west inner corner on the floor; x east, y up,
  z south. "North" is the wall with the blinds, west the kitchen, east the TV wall.
- The whole scene is turned one quarter turn clockwise when placed in the world
  (`mats.SCENE_TURNS`), so the TV-facing surfaces point world-south. Minecraft shades faces by
  world direction (north/south brighter than east/west), and the hero shot looks at those faces.

## Cameras

`tools/vp.py` finds vanishing points with a line-segment detector; two orthogonal vanishing points
give focal length, yaw and pitch. `tools/fitcam.py` then fits the camera to landmarks
(`tools/kwtgen/landmarks.py`). Results, in scene px and Minecraft angles relative to scene axes
(yaw 180 = looking north, 90 = west, -90 = east):

| shot | position (x, y, z) | yaw | pitch | focal px | vertical FOV | how |
|---|---|---|---|---|---|---|
| frame4 doorway | 60.3, 20.1, 113.9 | 162.3 | 1.2 | 789 | 49.8 | VPs (-1820,350) and (907,349); position fitted |
| frame3 close-up | 51.3, 19.6, 32.1 | 89.6 | 1.9 | 502 | 70.6 | free fit to 13 landmarks, rms 5 px |
| frame2 over shoulder | 27.0, 20.9, 23.0 | -72.4 | 0.74 | 944 | 41.8 | TV wall VP (3539,349), shelf corners and the near edge of the sofa back |
| frame1 bedroom | 160, 22, 154 | 182.34 | -1.10 | 650 | 58.3 | VP (613,375); 0.8° clockwise image roll |

The frames are wide-angle shots taken close to the subject, not telephoto shots: frame 3's camera
is about one block from the face.

## Bedroom (frame 1)

The bedroom is through the east side of the hall. Its generator uses local coordinates: add
112 to x and 96 to z to obtain scene coordinates. The camera is at (48, 22, 58) locally and
renders at the reference's native 1279 × 725. The floor and ceiling lines converge near (613,375);
the nearly horizontal lines converge far to the right. Together they constrain the lens more
reliably than guessing the field of view from the width of the character.

The ceiling corners, cornice lips and the gap between the curtains fix the frame of the room.
The wall is at z = −16, the ceiling at y = 59.5, and the cornice projects forward to z = −12.
The visible furniture was located by casting pixel rays onto the floor, desk and walls with that
camera, then checking a Minecraft render. Depths behind occluders are estimates: there is only
one view of the bedroom. The opening looks onto little snow-covered trees behind a translucent pane;
the curtains, cornice and radiator are separate geometry. The floor texture keeps the plank seams
and large contact shadows in place when the player leaves the camera.

To check the bedroom camera, run `python3 tools/fitcam.py frame1 --fix yaw --fix pitch --fix f`.
The annotated points are in bedroom-local coordinates. Positive roll rotates the picture clockwise
around its center; the other three presets use zero roll.

## Living room (frames 2, 3, 4)

Back-projecting floor points of frame 4 with its camera gave, relative to the camera:
fridge front plane 3.0 blocks west, the edge of the light kitchen floor strip 2.78 blocks west,
fridge north corner 3.1 blocks north, the hall wall corner 2.4 blocks north. Combined with frame 3:

- Interior 80 (x) by 75 (z) by 56 (y) px. The light kitchen floor strip is x 0..16.
- Kitchen along the west wall: four 16 px floor units (z 0..64) with a wooden counter at y 15..16,
  then a slim fridge (12 deep, 11.4 wide, 32 tall) whose doors face north along the counter. Wall
  cabinets at z 43..59 and z 5..17, a full-height range hood between them, an open wooden shelf unit
  on the counter's north end, a wooden rack with boxes on top of the fridge.
- The pendant lamp was triangulated from frames 3 and 4: it hangs at x 6, z 36, about 46 px up.
- North wall: wooden blinds across the whole wall (y 2..48), a pale header (48..52), a beam (52..56).
- Sofa: back's west face at x 27, z 10..49 (39 wide), seat top 10, back top 19.3, arms 18 and
  shorter than the seat. The seated character's hip position varies with the shot.
- A terraced blanket heap wraps the sofa's south-east corner (top about 15 px); a small one lies
  on the seat's north end.
- Yellow rug from the sofa front (x 47) east, south edge at z 57.5.
- The hall is south of the room; the opening spans x 16..59, the wall between is 16 thick. Frame 4's
  camera stands in the hall just east of the opening's east jamb.
- TV wall (east): from frame 2 at 18.56 px per model px. TV 24 x 16.5 on a white two-tier console
  (lower shelf top 8.15, top shelf top 13.8, 38 wide), centred at z 37. Lava lamp, cube figurine,
  soundbar, olive book, lavender console and gamepad as in the frame; plant in the north-east
  corner; a 16 x 16 painting above it; a small picture and a white ornament further south.

The picture playing on the TV is the TV glass region of frame 2, rectified onto the surface of the
3-D set. The room itself is geometry. The top of the sofa back at (606,695) and (1170,632) is a
useful check on the over-the-shoulder camera: fitting only the distant TV allows the sofa to hide
most of the console.

The three sitting frames show three different poses (`sit3` slouched back with the bucket between
the thighs, `sit4` hunched over the bucket, `sit2` turned to the south-east leaning forward), so
each shot switches the pose.

The figure fit holds those cameras fixed. In original frame pixels (origin at top left), useful
checks are the top rear corner of the head at about (960, 67) and the start of the near shoulder
at (721, 426) in frame 2. In frame 3 the screen-right hand tips up beside the bucket, with its
front lower edge from about (734, 613) to (856, 605). In frame 4 the near shoulder breaks the
outline at (683, 367) and the raised cuff reaches (787, 365). These are silhouette landmarks,
not whole-image similarity scores.

## Lighting

The frames are graded very dark with one warm bright subject (`tools/sample_colors.py` prints the
sampled values). Used so far: night, "moody" brightness (gamma 0), an invisible light block over the
rug as TV glow, the figure rendered with a fixed light level per pose, and the entity light
directions replaced per shot so the figure is lit from the TV (`LightingMixin`).

The shot look adds a finer lighting field, baked from the same cuboids and display transforms as
Minecraft (including the current pose). Each model pixel stores visibility to the TV/window and
fill light, local openness, and whether it lies on the luminous TV glass. It contains no camera
colours or reference pixels. A depth-aware world-render pass applies that field to the live game:
receivers and shadows remain in world space if you move the camera. A second pass focuses the lens
at the subject distance. Neither pass touches the HUD; leaving the preset releases its render target.

In the doorway shot the counter front passes (349, 392) and (420, 387) at drawer/oven seams, and ends at (471, 383). Back-projecting to counter height gives a roughly 35 px run at x 9.8, starting at z 29. A shallower return supports the dishes against the west wall. The living-room blind pitch measures about 2.32 px on the rectified window plane; its cool sash is visible through the gaps.
