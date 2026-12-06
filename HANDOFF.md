# Handoff

Status notes for whoever continues this work. Updated at every pushed checkpoint.

## Goal

Rebuild the scene shown in `reference/frame*.png` inside real Minecraft, as close to 1:1 as possible,
using a mod. The four frames are the acceptance target: each has a matching camera preset, and the
headless render of that preset is compared against the frame.

## Checkpoint log

- **0 — skeleton.** Fabric 1.20.1 mod skeleton (generic prop blocks registered from
  `kwt_index.json`, `/kwt` commands, FOV override mixin, headless shot service), reference frames,
  Gradle wrapper. Nothing scene-specific yet.
- **1 — mesh props and shader flashlight.** Blockbuster OBJ props in `props/` are imported as triangle-mesh
  blocks (`tools/kwtgen/mesh.py`, `client/MeshModel.java`). `scene.spot(...)` adds a white shader spotlight
  (`client/Flashlight.java`, `shaders/core/flashlight.*`): a full-screen pass relights the frame from the depth
  buffer, with no Minecraft light level involved. The phone leans on the sofa front with its LED aimed at the
  TV wall; shots `phone` and `beam` check it. Not done: the spotlight casts no shadows, so it lights surfaces
  behind obstacles that face it.
