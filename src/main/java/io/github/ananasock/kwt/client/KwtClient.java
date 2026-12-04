package io.github.ananasock.kwt.client;

import io.github.ananasock.kwt.KwtMod;
import io.github.ananasock.kwt.SceneIndex;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.blockrenderlayer.v1.BlockRenderLayerMap;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.world.level.block.Block;
import org.joml.Vector3f;

public class KwtClient implements ClientModInitializer {
    /** Vertical FOV in degrees while a camera shot is active, otherwise negative. */
    public static volatile double fovOverride = -1;
    /** Clockwise image-space roll in degrees for the active shot, otherwise zero. */
    public static volatile double rollOverride;
    /** Entity light directions of the active shot (see LightingMixin), or null for vanilla. */
    public static volatile Vector3f keyLight;
    public static volatile Vector3f fillLight;
    private static Double previousGamma;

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
            float[] key = {buf.readFloat(), buf.readFloat(), buf.readFloat()};
            float[] fill = {buf.readFloat(), buf.readFloat(), buf.readFloat()};
            double roll = buf.isReadable(Double.BYTES) ? buf.readDouble() : 0;
            String shot = buf.isReadable() ? buf.readUtf() : null;
            client.execute(() -> applyCamera(client, fov, gamma, roll, Float.isNaN(key[0]) ? null : key, fill, shot == null ? null : KwtMod.INDEX.shot(shot)));
        });
        ClientPlayConnectionEvents.DISCONNECT.register((handler, client) -> applyCamera(client, -1, -1, 0, null, null, null));

        SceneLook.init();
        ShotService.init();
    }

    /** Switches the camera overrides of a shot on; a negative fov switches them off again. */
    public static void applyCamera(Minecraft client, double fov, double gamma, double roll, float[] key, float[] fill, SceneIndex.Shot shot) {
        SceneLook.select(shot);
        fovOverride = fov;
        rollOverride = fov > 0 ? roll : 0;
        if (fov > 0 && gamma >= 0) {
            if (previousGamma == null) previousGamma = client.options.gamma().get();
            client.options.gamma().set(gamma);
        } else if (previousGamma != null) {
            client.options.gamma().set(previousGamma);
            previousGamma = null;
        }
        if (fov > 0 && key != null && fill != null) {
            keyLight = new Vector3f(key[0], key[1], key[2]);
            fillLight = new Vector3f(fill[0], fill[1], fill[2]);
        } else {
            keyLight = null;
            fillLight = null;
        }
    }
}
