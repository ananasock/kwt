# Blockbuster Animator patch (Minecraft 1.12.2, Forge)

This directory modifies the **Animator already present in the supplied customized Blockbuster 2.7.2 JAR**. It is separate from the Fabric 1.20.1 scene project in the parent directory. The upstream Blockbuster 2.7.1 release is not a substitute for the input.

## Build

With Python 3.8+, curl and a JDK 17, run:

```sh
python3 animator-patch/build.py "/path/to/original/blockbuster-2.7.2-1.12.2.jar" --test
```

The script checks the original file's SHA-256, downloads checksum-pinned compile-time dependencies, and writes a Java 8 mod to `animator-patch/build/blockbuster-2.7.2-1.12.2-animator-timeline.jar`. It doesn't install anything or package Minecraft, Forge, McLib, or Metamorph. Keep the original for rollback.

## Install

Back up your recordings and close the game. Replace your Blockbuster JAR in the **Forge 1.12.2** profile's `mods` directory; do not keep both copies there. Keep McLib 2.4.3 and Metamorph 1.4 installed. The output is not a Fabric mod.

## Using the Animator

Open the recording editor, load a recording and switch to Animator (Tab). The **…** button beside the pose tools also exposes the editing commands without keyboard shortcuts.

- **Undo / redo:** Ctrl+Z undoes the last edit; Ctrl+Y or Ctrl+Shift+Z reapplies it. History is local to the editor, not a backup of the recording.
- **Timeline:** the playhead shows where you are; transition bars lead up to the editable pose key. One second is 20 ticks.
- **Layer one limb:** on the source recording select a limb, such as `right_arm`. Put the playhead on the first tick and choose **… → Layer: mark source start**. Move to the last tick and choose **… → Layer: copy through current tick**. On the destination recording, choose the same limb and the tick where the motion should begin, then choose **… → Layer: apply to selected limb here**. **Ctrl+Shift+L** performs the current step. Use **… → Cancel limb layer** to discard the selection.

For example, copy the arm from a waving recording onto a walking recording of the same custom model. The result is baked into ordinary recording actions; it doesn't add a new server-side animation format or a live, independently adjustable track. Keep a copy of the original if you want to change the source motion later.

## Credits

[Blockbuster](https://github.com/mchorse/blockbuster) is by McHorse and contributors. The custom Animator from the input is retained. The incremental patch sources here are distributed under GPLv3, as is upstream Blockbuster; see [COPYING](COPYING).
