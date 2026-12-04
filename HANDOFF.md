# Handoff

Status notes for whoever continues this work. Updated at every pushed checkpoint.

## Goal

Rebuild the scene shown in `reference/frame*.png` inside real Minecraft, as close to 1:1 as possible,
using a mod. The four frames are the acceptance target: each has a camera preset (`/kwt shot frameN`)
and the headless render of that preset is compared against the frame.

## How to work

- Read `README.md` (layout of the repo, the render loop) and `docs/SCENE.md` (measurements).
- `tools/render.sh frame3` regenerates everything and renders with the real client in ~40 s.
  `python3 tools/compare.py frame3 --mode pair` builds the comparison; add `--gamma 1.0` to compare
  without brightening the (very dark) reference.
- Never run `tools/render.sh` in the same step that edits the generator files: writes and commands
  issued together are not ordered.
- Geometry is authored in model px in `tools/kwtgen/props.py` (front toward -z, local +x on the
  viewer's left) and placed in `layout.py` with quarter turns. Free rotations go through
  `scene.display()` (block displays); the character is posed in `layout.poses()`.
- `src/generated/resources` is generated output but committed, so the mod builds without Python.
- Colours in `actor.py` and `props.py` for the figure and the bucket are matched to frame 3 as lit,
  not "true" albedo; the figure's brightness is set per pose (`bright=(block, sky)`).

## State by frame

| frame | state |
|---|---|
| frame3 close-up on the sofa | Camera fitted; room, kitchen, sofa, heaps, figure and bucket in place. Needs polish. |
| frame4 through the doorway | Camera fitted; composition matches. Hunched pose `sit4` is a first guess. |
| frame2 over the shoulder | TV wall matches well; the foreground figure pose is approximate (reference is blurred). |
| frame1 bedroom | Not built yet. |

## Next steps, most valuable first

1. Bedroom for frame 1: window wall with navy curtains and pale cornice, white desk with two
   monitors along the right wall, black/orange gaming chair with a white hood and navy cloth,
   pinned notes on the right wall, blue/yellow rug, white heap with food at the left, floor clutter,
   standing pose seen from behind. Camera estimate: f about 700 px, looking at the window wall.
2. Lighting pass against the unbrightened frames (background is still too bright in places).
3. Per-prop polish from zoomed crops (`tools/crop.py`): TV picture, fridge rack, counter clutter,
   blinds (cut-out gaps), heap shapes, the hall rack at the right edge of frame 4.
4. Optional: a post-processing grade (vignette, desaturation) switched on with the shots.
5. Release packaging: built jar and a prebuilt world.

## Checkpoint log

- **0 — skeleton.** Fabric 1.20.1 mod, generic prop blocks registered from `kwt_index.json`,
  `/kwt` commands, FOV override, headless shot service, reference frames.
- **1 — pipeline.** Scene compiler, headless render loop, comparison and camera-fitting tools.
- **2 — living room.** Room shell, kitchen, sofa, heaps, TV wall, clutter, posed figure with
  painted skin, fitted cameras for frames 2–4.
- **3 — figure lighting.** Per-shot key/fill light directions for entities (`LightingMixin`, sent with
  the camera packet), `docs/SCENE.md`. `./gradlew build` and `tools/render.sh frame2 frame3 frame4`
  verified after these changes.
