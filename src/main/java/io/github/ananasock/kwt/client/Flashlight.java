package io.github.ananasock.kwt.client;

import com.mojang.blaze3d.pipeline.RenderTarget;
import com.mojang.blaze3d.pipeline.TextureTarget;
import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import io.github.ananasock.kwt.KwtMod;
import io.github.ananasock.kwt.SceneIndex;
import java.util.List;
import net.fabricmc.fabric.api.client.rendering.v1.CoreShaderRegistrationCallback;
import net.fabricmc.fabric.api.client.rendering.v1.WorldRenderContext;
import net.fabricmc.fabric.api.client.rendering.v1.WorldRenderEvents;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4f;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL30;

/**
 * Shader spotlights from kwt_index.json ("spots"). They do not touch Minecraft's light levels: after
 * the world is drawn, a full-screen pass rebuilds each pixel's position from the depth buffer and
 * relights the pixels inside the cone (shaders/core/flashlight.fsh).
 */
public final class Flashlight {
    private static ShaderInstance shader;
    private static TextureTarget copy;

    private Flashlight() {
    }

    public static void init() {
        CoreShaderRegistrationCallback.EVENT.register(context -> context.register(
                new ResourceLocation(KwtMod.MOD_ID, "flashlight"), DefaultVertexFormat.POSITION, s -> shader = s));
        WorldRenderEvents.LAST.register(Flashlight::render);
    }

    private static void render(WorldRenderContext context) {
        List<SceneIndex.Spot> spots = KwtMod.INDEX.spots;
        if (shader == null || spots.isEmpty()) return;
        RenderTarget main = Minecraft.getInstance().getMainRenderTarget();
        if (copy == null) {
            copy = new TextureTarget(main.width, main.height, true, Minecraft.ON_OSX);
        } else if (copy.width != main.width || copy.height != main.height) {
            copy.resize(main.width, main.height, Minecraft.ON_OSX);
        }
        Vec3 cam = context.camera().getPosition();
        Matrix4f inverse = new Matrix4f(context.projectionMatrix()).mul(context.matrixStack().last().pose()).invert();

        RenderSystem.disableDepthTest();
        RenderSystem.depthMask(false);
        RenderSystem.disableCull();
        RenderSystem.disableBlend();
        for (SceneIndex.Spot spot : spots) {
            Vec3 rel = new Vec3(spot.pos[0], spot.pos[1], spot.pos[2]).subtract(cam);
            if (rel.length() > spot.range + 128) continue;
            // The pass reads the frame it rewrites, so it samples a copy of colour and depth.
            GlStateManager._glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER, main.frameBufferId);
            GlStateManager._glBindFramebuffer(GL30.GL_DRAW_FRAMEBUFFER, copy.frameBufferId);
            GlStateManager._glBlitFrameBuffer(0, 0, main.width, main.height, 0, 0, main.width, main.height,
                    GL11.GL_COLOR_BUFFER_BIT | GL11.GL_DEPTH_BUFFER_BIT, GL11.GL_NEAREST);
            main.bindWrite(false);

            shader.setSampler("ColorSampler", copy.getColorTextureId());
            shader.setSampler("DepthSampler", copy.getDepthTextureId());
            shader.safeGetUniform("InvViewProj").set(inverse);
            shader.safeGetUniform("LightPos").set((float) rel.x, (float) rel.y, (float) rel.z);
            shader.safeGetUniform("LightDir").set(spot.dir[0], spot.dir[1], spot.dir[2]);
            shader.safeGetUniform("LightColor").set(spot.color[0], spot.color[1], spot.color[2]);
            shader.safeGetUniform("LightParams").set(spot.intensity, spot.range,
                    (float) Math.cos(Math.toRadians(spot.inner)), (float) Math.cos(Math.toRadians(spot.outer)));
            RenderSystem.setShader(() -> shader);
            BufferBuilder buffer = Tesselator.getInstance().getBuilder();
            buffer.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION);
            buffer.vertex(-1, -1, 0).endVertex();
            buffer.vertex(1, -1, 0).endVertex();
            buffer.vertex(1, 1, 0).endVertex();
            buffer.vertex(-1, 1, 0).endVertex();
            BufferUploader.drawWithShader(buffer.end());
        }
        RenderSystem.enableCull();
        RenderSystem.depthMask(true);
        RenderSystem.enableDepthTest();
    }
}
