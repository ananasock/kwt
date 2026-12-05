# Animator timeline clarity patch

This Java 8-compatible offline patcher targets Blockbuster 2.7.2 for Minecraft 1.12.2. It adds a compact timeline overlay to `GuiAnimatorPanel.draw(GuiContext)`: the current frame and selected limb, a playhead, and markers from `PoseKeyframes.keyTicks(record)`. The selected pose key is highlighted separately from the moving playhead.

Build and test with the repository Gradle wrapper:

```sh
../../gradlew test jar
```

Patch a copy of the original mod jar with:

```sh
java -jar build/libs/blockbuster-animator-timeline-patch-1.0.0.jar original.jar patched.jar
```

The patcher leaves the source jar unchanged and removes stale signature files from the patched copy. The transformer only modifies the animator panel's draw method; it does not target key handling, undo/redo, or layer commands.
