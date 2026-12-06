package io.github.ananasock.kwt.client;

import io.github.ananasock.kwt.KwtMod;
import io.github.ananasock.kwt.SceneIndex;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.blockrenderlayer.v1.BlockRenderLayerMap;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.world.level.block.Block;

public class KwtClient implements ClientModInitializer {
    /** Vertical FOV in degrees while a camera shot is active, otherwise negative. */
    public static volatile double fovOverride = -1;

    @Override
    public void onInitializeClient() {
        for (SceneIndex.BlockDef def : KwtMod.INDEX.blocks) {
            Block block = KwtMod.BLOCKS.get(def.id);
            if (block == null) continue;
            if ("translucent".equals(def.layer)) {
                BlockRenderLayerMap.INSTANCE.putBlock(block, RenderType.translucent());
            } else if (!"solid".equals(def.layer)) {
                BlockRenderLayerMap.INSTANCE.putBlock(block, RenderType.cutout());
            }
        }

        ClientPlayNetworking.registerGlobalReceiver(KwtMod.CAMERA_PACKET, (client, handler, buf, responseSender) -> {
            double fov = buf.readDouble();
            double gamma = buf.readDouble();
            client.execute(() -> {
                fovOverride = fov;
                if (gamma >= 0) client.options.gamma().set(gamma);
            });
        });

        MeshModel.register();
        Flashlight.init();
        ShotService.init();
    }
}
