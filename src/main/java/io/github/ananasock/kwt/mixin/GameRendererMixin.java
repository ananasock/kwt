package io.github.ananasock.kwt.mixin;

import io.github.ananasock.kwt.client.KwtClient;
import net.minecraft.client.Camera;
import net.minecraft.client.renderer.GameRenderer;
import org.joml.Matrix4f;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Camera shots use lens-like fields of view that the vanilla slider (30..110) cannot reach. The
 * reference frames are also off-centre crops of slightly rolled shots, so a shot can shift the
 * principal point and roll the camera about its optical axis.
 */
@Mixin(GameRenderer.class)
public class GameRendererMixin {
    @Inject(method = "getFov", at = @At("RETURN"), cancellable = true)
    private void kwt$overrideFov(Camera camera, float partialTicks, boolean useFovSetting,
            CallbackInfoReturnable<Double> cir) {
        if (useFovSetting && KwtClient.fovOverride > 0) {
            cir.setReturnValue(KwtClient.fovOverride);
        }
    }

    @Inject(method = "getProjectionMatrix", at = @At("RETURN"), cancellable = true)
    private void kwt$lensShiftAndRoll(double fov, CallbackInfoReturnable<Matrix4f> cir) {
        float roll = KwtClient.roll;
        float sx = KwtClient.shiftX;
        float sy = KwtClient.shiftY;
        if (KwtClient.fovOverride > 0 && (roll != 0 || sx != 0 || sy != 0)) {
            // Shift in clip space moves the principal point; the roll turns view space first.
            Matrix4f m = new Matrix4f().translation(sx, sy, 0).mul(cir.getReturnValue());
            m.rotateZ((float) Math.toRadians(roll));
            cir.setReturnValue(m);
        }
    }
}
