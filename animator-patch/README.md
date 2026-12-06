# Blockbuster Animator patch (Minecraft 1.12.2, Forge)

This directory modifies the **Animator already present in the supplied customized Blockbuster 2.7.2 JAR**. It is separate from the Fabric 1.20.1 scene project in the parent directory. The upstream Blockbuster 2.7.1 release is not a substitute for the input.

## Build

With Python 3.8+, curl and a JDK 17, run:

```sh
python3 animator-patch/build.py "/path/to/original/blockbuster-2.7.2-1.12.2.jar" --test
```

The script checks the original file's SHA-256, downloads checksum-pinned compile-time dependencies, and writes a Java 8 mod to `animator-patch/build/blockbuster-2.7.2-1.12.2-animator.jar`. It doesn't install anything or package Minecraft, Forge, McLib, or Metamorph. Keep the original for rollback.

## Install

Back up your recordings and close the game. Replace your Blockbuster JAR in the **Forge 1.12.2** profile's `mods` directory; do not keep both copies there. Keep McLib 2.4.3 and Metamorph 1.4 installed. The output is not a Fabric mod.

## Credits

[Blockbuster](https://github.com/mchorse/blockbuster) is by McHorse and contributors. The custom Animator from the input is retained. The incremental patch sources here are distributed under GPLv3, as is upstream Blockbuster; see [COPYING](COPYING).
