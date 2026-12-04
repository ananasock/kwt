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
| frame1 bedroom | Full room, standing figure, desk and chair, window, rug, snack pile and clutter. Camera roll is fitted; the shape of the draped clothing and contact lighting are approximate. |
| frame2 over the shoulder | The camera now clears the sofa back; the TV, shelf reflection and turned head are visible. The foreground is sharper than the reference. |
| frame3 close-up on the sofa | Head, wrists and striped bucket fitted in the close-up. The face and chips still have flatter shading than the original. |
| frame4 through the doorway | Camera and scene in place, including spaced blind slats. The hunched pose and kitchen lighting are still approximate. |

The [comparison sheet](docs/reference-check.webp) shows the reference (left) and real client
capture (right), both at original exposure. To reproduce: `tools/render.sh all`, then
`python3 tools/compare.py frame1 frame2 frame3 frame4 --mode pair --gamma 1`.

## Next steps, most valuable first

1. Refine directional light and contact shadows: the chair cloth in frame 1, kitchen floor in
   frame 4, and face and bucket in frame 3 are useful comparison regions.
2. Refine the silhouette of the hunched figure in frame 4 and the foreground shoulder in frame 2.
3. Per-prop polish from zoomed crops (`tools/crop.py`): hood folds, fridge rack, counter clutter,
   blanket heaps and the hall rack.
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
- **4 — four shots.** Added the bedroom and standing pose; refitted the TV shot, seated close-up,
  and bucket; modeled the blind slats and outside view. All four presets now render in-game.
