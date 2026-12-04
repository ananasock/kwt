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
| frame2 over the shoulder | The head corner, cheek, shoulder and sweater band are fitted together with the TV camera held fixed. Foreground focus and console lighting still need a client comparison. |
| frame3 close-up on the sofa | The stepped glasses, cuffs, upturned hand and folded chips have been refitted. Contact shadows from the bucket onto the wrists are still missing. |
| frame4 through the doorway | The lowered head, shoulder and raised forearm follow the doorway profile. The kitchen floor still lacks the directional light in the reference. |

The [comparison sheet](docs/reference-check.webp) shows the references at original exposure
beside the current Minecraft captures. Reproduce it with `tools/render.sh all`, then
`python3 tools/compare.py --checkpoint docs/reference-check.webp`.

## Next steps, most valuable first

1. Refine directional light and contact shadows: the chair cloth in frame 1, kitchen floor in
   frame 4, and face and bucket in frame 3 are useful comparison regions.
2. Per-prop polish from zoomed crops (`tools/crop.py`): hood folds, fridge rack, counter clutter,
   blanket heaps and the hall rack.
3. Add shot-specific focus to match the soft foreground in frame 2.
4. Release packaging: built jar and a prebuilt world.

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
- **5 — seated figure.** Refit the three seated poses against reference corners and sleeve seams;
  revised the glasses, skin, sweater and snack bucket. Built the jar and checked the posed models
  with Minecraft's model baker, then regenerated the resources and rendered all four presets
  in the real client. The shoulder and hand shapes read better; directional light is still flat.
- **6 — world lighting and focus.** Added soft lamp visibility and local contact shading baked
  from the posed geometry, plus distance-based lens focus. The TV glass keeps its own exposure.
  All four presets ran in the real client; occlusion of the frame 3 left hand by the cushion,
  blanket shape and several lighting/material mismatches are still visible.
- **7 — sofa and snacks.** Replaced the round blanket mound with hanging folds, brought the
  left hand out of the cushion, and gave the chips individual orientations around the rim.
- **8 — kitchen and blinds.** Fitted the oven, drawers and end rack to the doorway view; added
  glazed tile, mugs, pan, window sash, dusk courtyard and measured blind spacing. Rendered and
  compared all four shots, with no camera changes.
- **9 — bedroom foreground.** Refit the standing arms, knit and head palette; draped a stepped
  hood and trouser legs on the swivel chair; rebuilt the takeout cartons, snacks and controller
  on the bed. Compared the bedroom with the unchanged camera in the actual client.
- **10 — TV wall.** Fitted the film glass to the screen opening, opened the plant canopy into
  branches, and added shelf bounce, the figurine and a modest highlight bloom. All four shots
  rendered successfully. Shelf shading and the over-the-shoulder depth of field still differ.
- **11 — contact and doorway detail.** The close-up arm fit now includes clearance above the
  cushion. Reoriented the fallen cup and mug using the floor plane, and added the yellow hall
  textile and its banded frame. Checked both affected shots in Minecraft.
- **12 — folded paper and camera verification.** Replaced stacked paper rings with eight inclined
  tapered panels per cup; folded and clipped the chips and shaded the seated waistband. Ordinary
  headless captures now run the player-facing `/kwt shot` command. All four presets reached their
  recorded eye, FOV and native size; an explicit override pass and `/kwt free` also succeeded.
