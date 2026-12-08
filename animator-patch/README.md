# Blockbuster Animator patch (Minecraft 1.12.2, Forge)

This directory modifies the **Animator already present in the supplied customized Blockbuster 2.7.2 JAR**. It is separate from the Fabric 1.20.1 scene project in the parent directory. The upstream Blockbuster 2.7.1 release is not a substitute for the input.

## Build

With Python 3.8+, curl and a JDK 17, run:

```sh
python3 animator-patch/build.py "/path/to/original/blockbuster-2.7.2-1.12.2.jar" --test
```

The script checks the original file's SHA-256, downloads checksum-pinned compile-time dependencies, and writes a Java 8 mod to `animator-patch/build/blockbuster-2.7.2-1.12.2-animator-spline-link.jar`. It doesn't install anything or package Minecraft, Forge, McLib, or Metamorph. Keep the original for rollback.

## Install

Back up your recordings and close the game. Replace your Blockbuster JAR in the **Forge 1.12.2** profile's `mods` directory; do not keep both copies there. Keep McLib 2.4.3 and Metamorph 1.4 installed. The output is not a Fabric mod.

## Using the Animator

Open the recording editor, load a recording and switch to Animator (Tab). The **…** button beside the pose tools also exposes the editing commands without keyboard shortcuts.

- **Undo / redo:** Ctrl+Z undoes the last edit; Ctrl+Y or Ctrl+Shift+Z reapplies it. History is local to the editor, not a backup of the recording.
- **Timeline:** the Animator opens a dedicated timeline fitted to the whole recording. The ruler is in seconds; the header also gives the exact recording tick (20 ticks per second). Gold diamonds are editable pose keys and blue bars show the time spent blending into them. Non-pose actions, when present, have their own purple track. The ordinary recording editor retains its original action grid.
- **Navigate and edit:** click or drag the ruler to scrub. Click a diamond to select its pose, or drag it horizontally to move the key and its transition together without crossing a neighboring morph action. Insert a pose with **I**; remove the current key with **Delete**. The header has previous key, play/pause, next key, zoom, and **Fit** controls. The wheel zooms around the pointer; Shift+wheel, middle-drag, or dragging the overview bar pans. Use the recording editor for raw action editing.
- **Layer one limb:** on the source recording select a limb, such as `right_arm`. Put the playhead on the first tick and choose **… → Layer: mark source start**. Move to the last tick and choose **… → Layer: copy through current tick**. On the destination recording, choose the same limb and the tick where the motion should begin, then choose **… → Layer: apply to selected limb here**. **Ctrl+Shift+L** performs the current step. Use **… → Cancel limb layer** to discard the selection.

- **Give another morph an existing item:** select the attached item in the source Animator limb list, then **Attach / reuse… → Copy attachment**. Open the destination recording, select its hand or another limb, and choose **Attach / reuse… → Paste here**. The source stays intact. Placement, scale, rotation, nested morph data and equipment travel with the copy. It is added at this pose key and to subsequent keys of the same model with that limb, as one undoable edit.
- **Other sources:** use **Choose a saved morph…** for an item already in the morph library, **Copy this morph** to reuse the entire current morph, or **Attach item in hand** to copy your held stack without consuming it. A held Blockbuster model block with a saved morph attaches its model, not the block icon. Metamorph's native **Copy body part** clipboard also works with **Paste here**. If your item is itself the current morph and has no limbs, use **… → Copy this morph**, then paste it onto the other morph. In a short window, the attachment commands also live in **…**.

For example, copy the arm from a waving recording onto a walking recording of the same custom model. The result is baked into ordinary recording actions; it doesn't add a new server-side animation format or a live, independently adjustable track. Keep a copy of the original if you want to change the source motion later.

## Credits

[Blockbuster](https://github.com/mchorse/blockbuster) is by McHorse and contributors. The custom Animator from the input is retained. The incremental patch sources here are distributed under GPLv3, as is upstream Blockbuster; see [COPYING](COPYING).

Overlapping transitions hand off from the pose already reached at the later action's start. Extending the later key cannot move it ahead of an earlier morph. The timeline shows track and time labels only; editing instructions are kept here instead of over the animation.

**Choosing an interpolation:** select a pose key and press its interpolation button on the right. A grid of all 31 easing types opens, grouped by family (Linear, Quadratic, Cubic, Exponential, Back, Elastic, Bounce, Sine, Quartic, Quintic, Circle) with In, Out and In/Out columns. Every cell animates its own curve; hovering one enlarges it in the preview strip together with a moving marker so you can judge the motion before applying it. Click a cell to apply it. Escape or a click outside closes the grid without changes. The change is a single undoable edit and the button shows the current type.

**Linking two points:** hold **Ctrl** and click two points on the timeline (a pose key or any empty tick). The first click only marks a start, shown with a blue marker; Escape cancels it. The second click creates the animation from the first point to the second. The first point becomes a plain hold key, nothing is inferred from the previous state, and any other morph action in between prevents the link. It is one undoable edit.

**Spline default setting:** Blockbuster settings → General → *Animator: spline default* (on by default). When on, a new key or link that would use the stock Linear curve uses the smooth spline-style curve instead. McLib has no true spline for poses, so this is Cubic In/Out; a curve you picked yourself is never changed. New keys still copy the previous key's curve, so only a key that would be Linear is affected.
