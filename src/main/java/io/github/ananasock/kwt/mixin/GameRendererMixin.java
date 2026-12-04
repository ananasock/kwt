package io.github.ananasock.kwt.mixin;

import io.github.ananasock.kwt.client.KwtClient;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.GameRenderer;
import org.joml.Matrix4f;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Camera shots use lens-like fields of view that the vanilla slider (30..110) cannot reach. */
@Mixin(GameRenderer.class)
public class GameRendererMixin {
    @Inject(method = "getFov", at = @At("RETURN"), cancellable = true)
    private void kwt$overrideFov(Camera camera, float partialTicks, boolean useFovSetting,
            CallbackInfoReturnable<Double> cir) {
        if (useFovSetting && KwtClient.fovOverride > 0) {
            cir.setReturnValue(KwtClient.fovOverride);
        }
    }

    @ModifyArg(method = "renderLevel", at = @At(value = "INVOKE", target =
            "Lnet/minecraft/client/renderer/LevelRenderer;prepareCullFrustum(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/world/phys/Vec3;Lorg/joml/Matrix4f;)V"), index = 2)
    private Matrix4f kwt$rollCullProjection(Matrix4f projectionMatrix) {
        return kwt$rollProjection(projectionMatrix);
    }

    @ModifyArg(method = "renderLevel", at = @At(value = "INVOKE", target =
            "Lnet/minecraft/client/renderer/LevelRenderer;renderLevel(Lcom/mojang/blaze3d/vertex/PoseStack;FJZLnet/minecraft/client/Camera;Lnet/minecraft/client/renderer/GameRenderer;Lnet/minecraft/client/renderer/LightTexture;Lorg/joml/Matrix4f;)V"), index = 7)
    private Matrix4f kwt$rollWorldProjection(Matrix4f projectionMatrix) {
        return kwt$rollProjection(projectionMatrix);
    }

    private Matrix4f kwt$rollProjection(Matrix4f projectionMatrix) {
        double roll = KwtClient.rollOverride;
        if (roll == 0) return projectionMatrix;

        var window = Minecraft.getInstance().getWindow();
        int width = window.getWidth();
        int height = window.getHeight();
        if (width <= 0 || height <= 0) return projectionMatrix;

        float aspect = (float) width / height;
        float radians = (float) Math.toRadians(roll);
        // NDC has Y up; compensate for viewport aspect to rotate in screen pixels.
        return new Matrix4f().scale(1.0f, aspect, 1.0f)
                .rotateZ(-radians)
                .scale(1.0f, 1.0f / aspect, 1.0f)
                .mul(projectionMatrix);
    }
}
