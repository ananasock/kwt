package io.github.ananasock.kwt.client;

import com.mojang.blaze3d.pipeline.RenderTarget;
import com.mojang.blaze3d.pipeline.TextureTarget;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import io.github.ananasock.kwt.SceneIndex;
import net.fabricmc.fabric.api.client.rendering.v1.CoreShaderRegistrationCallback;
import net.fabricmc.fabric.api.client.rendering.v1.WorldRenderContext;
import net.fabricmc.fabric.api.client.rendering.v1.WorldRenderEvents;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.resources.ResourceLocation;
import org.joml.Matrix4f;
import org.lwjgl.opengl.GL11;

/** Lighting and lens passes for a preset. Free play and the HUD never go through them. */
final class SceneLook {
    private static ShaderInstance lighting, lens;
    private static SceneIndex.Look look;
    private static ResourceLocation visibility;
    private static TextureTarget lit;
    private static final Matrix4f inverse = new Matrix4f();

    static void init() {
        CoreShaderRegistrationCallback.EVENT.register(ctx -> {
            ctx.register(new ResourceLocation("kwt", "scene_light"), DefaultVertexFormat.POSITION, s -> lighting = s);
            ctx.register(new ResourceLocation("kwt", "scene_lens"), DefaultVertexFormat.POSITION, s -> lens = s);
        });
        WorldRenderEvents.END.register(SceneLook::render);
    }

    static void select(SceneIndex.Shot shot) {
        look = shot == null ? null : shot.look;
        visibility = look == null ? null : new ResourceLocation("kwt", "textures/look/" + shot.name + ".png");
        if (look == null && lit != null) {
            lit.destroyBuffers();
            lit = null;
        }
    }

    private static void render(WorldRenderContext ctx) {
        if (look == null || lighting == null || lens == null) return;
        Minecraft mc = Minecraft.getInstance();
        RenderTarget main = mc.getMainRenderTarget();
        if (main.width <= 0 || main.height <= 0) return;
        if (lit == null || lit.width != main.width || lit.height != main.height) {
            if (lit != null) lit.destroyBuffers();
            lit = new TextureTarget(main.width, main.height, true, Minecraft.ON_OSX);
            lit.setFilterMode(GL11.GL_LINEAR);
        }
        lit.copyDepthFrom(main);
        RenderSystem.disableDepthTest();
        RenderSystem.depthMask(false);
        RenderSystem.disableBlend();
        try {
            lit.bindWrite(true);
            lighting.setSampler("SceneColour", main.getColorTextureId());
            lighting.setSampler("SceneDepth", main.getDepthTextureId());
            lighting.setSampler("Visibility", mc.getTextureManager().getTexture(visibility).getId());
            lighting.safeGetUniform("WorldFromClip").set(inverse.set(ctx.projectionMatrix())
                    .mul(ctx.matrixStack().last().pose()).invert());
            var eye = ctx.camera().getPosition();
            lighting.safeGetUniform("Eye").set((float) eye.x, (float) eye.y, (float) eye.z);
            vector(lighting, "FieldOrigin", look.origin);
            vector(lighting, "FieldSize", look.size);
            vector(lighting, "Key", look.key);
            vector(lighting, "Fill", look.fill);
            vector(lighting, "KeyColour", look.keyColour);
            vector(lighting, "FillColour", look.fillColour);
            vector(lighting, "Ambient", look.ambient);
            vector(lighting, "Subject", look.subject);
            draw(lighting);

            main.bindWrite(true);
            lens.setSampler("SceneColour", lit.getColorTextureId());
            lens.setSampler("SceneDepth", lit.getDepthTextureId());
            lens.safeGetUniform("Lens").set(look.focus, look.aperture, ctx.projectionMatrix().m22(),
                    ctx.projectionMatrix().m32());
            lens.safeGetUniform("FieldGlow").set(18f, look.glow);
            draw(lens);
        } finally {
            main.bindWrite(true);
            RenderSystem.depthMask(true);
            RenderSystem.enableDepthTest();
        }
    }

    private static void vector(ShaderInstance shader, String name, float[] v) {
        if (v.length == 3) shader.safeGetUniform(name).set(v[0], v[1], v[2]);
        else shader.safeGetUniform(name).set(v[0], v[1], v[2], v[3]);
    }

    private static void draw(ShaderInstance shader) {
        BufferBuilder buf = Tesselator.getInstance().getBuilder();
        buf.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION);
        buf.vertex(-1, -1, 0).endVertex();
        buf.vertex(1, -1, 0).endVertex();
        buf.vertex(1, 1, 0).endVertex();
        buf.vertex(-1, 1, 0).endVertex();
        shader.apply();
        BufferUploader.draw(buf.end());
        shader.clear();
    }
}
