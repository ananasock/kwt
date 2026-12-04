package io.github.ananasock.kwt.client;

import io.github.ananasock.kwt.KwtMod;
import io.github.ananasock.kwt.SceneIndex;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.blockrenderlayer.v1.BlockRenderLayerMap;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.world.level.block.Block;
import org.joml.Vector3f;

public class KwtClient implements ClientModInitializer {
    /** Vertical FOV in degrees while a camera shot is active, otherwise negative. */
    public static volatile double fovOverride = -1;
    /** Entity light directions of the active shot (see LightingMixin), or null for vanilla. */
    public static volatile Vector3f keyLight;
    public static volatile Vector3f fillLight;
    /** Camera roll in degrees (clockwise seen from behind) and principal point shift in NDC units. */
    public static volatile float roll;
    public static volatile float shiftX;
    public static volatile float shiftY;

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
            float[] lens = {buf.readFloat(), buf.readFloat(), buf.readFloat()};
            client.execute(() -> applyCamera(client, fov, gamma, Float.isNaN(key[0]) ? null : key, fill, lens[0],
                    new float[] {lens[1], lens[2]}));
        });

        ShotService.init();
    }

    /** Switches the camera overrides of a shot on; a negative fov switches them off again. */
    public static void applyCamera(Minecraft client, double fov, double gamma, float[] key, float[] fill,
            float rollDegrees, float[] shift) {
        fovOverride = fov;
        roll = fov > 0 ? rollDegrees : 0;
        shiftX = fov > 0 && shift != null ? shift[0] : 0;
        shiftY = fov > 0 && shift != null ? shift[1] : 0;
        if (gamma >= 0) client.options.gamma().set(gamma);
        if (fov > 0 && key != null && fill != null) {
            keyLight = new Vector3f(key[0], key[1], key[2]);
            fillLight = new Vector3f(fill[0], fill[1], fill[2]);
        } else {
            keyLight = null;
            fillLight = null;
        }
    }
}
