# One corridor corner, built the old way and the new way

Two small Minecraft 1.12.2 worlds containing the same 9 x 6 block service-corridor corner.
Every block and every detail shape in them occurs in the team's own maps; only the arrangement is new.

| Folder | Style | Open it with |
|---|---|---|
| `worlds/NZ_style_OLD_ChiselsAndBits` | Older maps: the team's flat-textured block set, detail carved with Chisels & Bits | the INFECTED v1.1 pack |
| `worlds/NZ_style_NEW_LittleTiles` | Newer maps: Chisel-mod stone and brick, detail added with LittleTiles | the GhostREMONT v0.3.1 pack |

## Installing

1. Copy one world folder into the `saves` folder of the Minecraft instance that has the matching pack installed.
2. Start that pack and open Singleplayer. The worlds are listed as `NZ style - OLD (Chisels & Bits)` and
   `NZ style - NEW (LittleTiles)`.

Each world only works with its own pack, because its blocks come from that pack's mods
(old: `infected_0.7.jar` and Chisels & Bits; new: `gr_v0.3.jar`, Chisel, LittleTiles and CreativeCore).
Opening one in the other pack, or in plain Minecraft, will ask to delete the missing blocks.

Both are creative mode with cheats on. The world is empty apart from the build, and you start in the air
facing it, already flying.

## What to compare

| | Old: Chisels & Bits | New: LittleTiles |
|---|---|---|
| Blocks placed | 240 | 242 |
| Shell of plain full blocks | 168, the team's own blocks (`ifc:plate*`, `ifc:concrete*`) | 168, Chisel-mod blocks (`chisel:bricks2`, `andesite`, `cobblestone`, `brownstone`) |
| Hand-detailed blocks | 37 | 44 |
| What the detail is made of | 123,552 bits; detailed blocks are 82% solid on average | 110 boxes, 2.5 per block |
| Grid per block | always 16 | 2, 8 or 16, chosen per block |
| Materials inside the detail | 5 | 7 |
| Prop blocks from the team's mod | 30 (`ifc:*`) | 23 (`trials:*`) |
| Invisible collision on the open edge | 5 full barrier blocks | 5 thin barrier panes made in LittleTiles |

Where to look in the world:

- **Wall base and wall top.** Old: a 4-bit skirting and a 7-bit band of ceiling concrete, each let one bit
  into the face of a full wall block. New: the bottom and top wall blocks are split into two half-height
  boxes of different materials (grid of 2).
- **Door surround.** Old: a lining one bit thick carved into the neighbouring wall blocks. New: a 2-pixel
  trim box beside the door block.
- **Floor grate.** Old: a single layer of grate bits flush with the floor, with a vent prop block underneath.
  New: a frame, a grate layer and the duct with its flange, all inside one LittleTiles block, over water.
- **Ceiling duct.** Old: a row of vent prop blocks. New: an 8-pixel box per block with a collar on every
  second block.
- **Railing.** The same shape in both: 1-bit posts and rail in yellow concrete, 1-pixel rods in LittleTiles.
- **Props.** Same idea in both: one ready-made block per object from the team's own mod, facing stored in
  the block's metadata. Only the kit differs.

## How it was checked

Both worlds were opened in Minecraft 1.12.2 with Forge 14.23.5.2860 and their pack's mods, on a dedicated
server and through the Singleplayer menu. After the game saved and reloaded them, every block, tile entity
and light value matched what was written.

Not covered: the test client ran without the packs' client-only extras (OptiFine, voice chat, sound
filters). Both packs' resource packs only add OptiFine emissive and specular maps, so in the real packs
the lamps, exit sign and panels also glow, and shaders (if you use them) change the lighting. The
screenshots here do not show that.

## Contents

- `worlds/` the two world folders.
- `screenshots/` matching views of both builds (`old_*.png`, `new_*.png`); `*_first_load.png` is the view
  you get when the world opens.
- `generator/` the Python scripts that wrote the worlds, for reference. `make_worlds.py` holds the build
  itself. They read block IDs from the unpacked packs at fixed paths, so the paths at the bottom of that
  file need changing before it can be re-run elsewhere.
