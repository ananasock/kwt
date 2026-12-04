package io.github.ananasock.kwt.mixin;

import com.mojang.blaze3d.platform.Lighting;
import com.mojang.blaze3d.systems.RenderSystem;
import io.github.ananasock.kwt.client.KwtClient;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Entities (and with them the block displays that make up the character and loose props) are shaded
 * by two fixed directional lights. While a camera shot is active they are replaced by the shot's key
 * and fill directions, so the figure is lit from where the scene's light actually comes from.
 */
@Mixin(Lighting.class)
public class LightingMixin {
    @Inject(method = "setupLevel", at = @At("HEAD"), cancellable = true)
    private static void kwt$sceneLights(Matrix4f matrix, CallbackInfo ci) {
        Vector3f key = KwtClient.keyLight;
        Vector3f fill = KwtClient.fillLight;
        if (key != null && fill != null) {
            RenderSystem.setupLevelDiffuseLighting(key, fill, matrix);
            ci.cancel();
        }
    }
}
