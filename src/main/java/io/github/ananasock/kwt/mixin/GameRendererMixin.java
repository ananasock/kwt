package io.github.ananasock.kwt.mixin;

import io.github.ananasock.kwt.client.KwtClient;
import net.minecraft.client.Camera;
import net.minecraft.client.renderer.GameRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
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
}
