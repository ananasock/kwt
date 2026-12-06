package io.github.ananasock.kwt.client;

import com.google.gson.Gson;
import io.github.ananasock.kwt.KwtMod;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.function.Function;
import net.fabricmc.fabric.api.client.model.loading.v1.ModelLoadingPlugin;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.block.model.ItemOverrides;
import net.minecraft.client.renderer.block.model.ItemTransforms;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.Material;
import net.minecraft.client.resources.model.ModelBaker;
import net.minecraft.client.resources.model.ModelState;
import net.minecraft.client.resources.model.UnbakedModel;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.level.block.state.BlockState;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/**
 * Triangle-mesh block model for imported OBJ props. tools/kwtgen/mesh.py writes
 * assets/kwt/meshes/&lt;name&gt;.json; model ids kwt:mesh/&lt;name&gt; and kwt:item/mesh_&lt;name&gt; resolve here.
 */
public final class MeshModel implements UnbakedModel {
    private static final class Data {
        String texture;
        /** Per face: four vertices of x, y, z (blocks) and u, v (0..1). Triangles repeat the last one. */
        float[][] quads;
    }

    private final String name;

    private MeshModel(String name) {
        this.name = name;
    }

    public static void register() {
        ModelLoadingPlugin.register(plugin -> plugin.resolveModel().register(context -> {
            ResourceLocation id = context.id();
            if (!KwtMod.MOD_ID.equals(id.getNamespace())) return null;
            String path = id.getPath();
            if (path.startsWith("mesh/")) return new MeshModel(path.substring(5));
            if (path.startsWith("item/mesh_")) return new MeshModel(path.substring(10));
            return null;
        }));
    }

    @Override
    public Collection<ResourceLocation> getDependencies() {
        return List.of();
    }

    @Override
    public void resolveParents(Function<ResourceLocation, UnbakedModel> resolver) {
    }

    @Override
    public BakedModel bake(ModelBaker baker, Function<Material, TextureAtlasSprite> sprites, ModelState state,
                           ResourceLocation location) {
        Data data;
        try (InputStream in = MeshModel.class.getResourceAsStream("/assets/kwt/meshes/" + name + ".json")) {
            if (in == null) throw new IllegalStateException("Missing mesh " + name);
            try (Reader reader = new InputStreamReader(in, StandardCharsets.UTF_8)) {
                data = new Gson().fromJson(reader, Data.class);
            }
        } catch (java.io.IOException e) {
            throw new IllegalStateException("Failed to read mesh " + name, e);
        }
        TextureAtlasSprite sprite = sprites.apply(
                new Material(InventoryMenu.BLOCK_ATLAS, new ResourceLocation(data.texture)));
        Matrix4f rotation = state.getRotation().getMatrix();
        List<BakedQuad> quads = new ArrayList<>(data.quads.length);
        Vector3f[] p = new Vector3f[4];
        for (float[] q : data.quads) {
            for (int i = 0; i < 4; i++) {
                // Blockstate rotations turn the model about the block centre.
                p[i] = rotation.transformPosition(new Vector3f(q[i * 5] - 0.5f, q[i * 5 + 1] - 0.5f, q[i * 5 + 2] - 0.5f))
                        .add(0.5f, 0.5f, 0.5f);
            }
            Vector3f n = new Vector3f(p[1]).sub(p[0]).cross(new Vector3f(p[2]).sub(p[0]));
            if (n.lengthSquared() < 1e-12f) continue;
            n.normalize();
            int normal = (Math.round(n.x * 127) & 0xFF) | (Math.round(n.y * 127) & 0xFF) << 8
                    | (Math.round(n.z * 127) & 0xFF) << 16;
            int[] v = new int[32];
            for (int i = 0; i < 4; i++) {
                int o = i * 8;
                v[o] = Float.floatToRawIntBits(p[i].x);
                v[o + 1] = Float.floatToRawIntBits(p[i].y);
                v[o + 2] = Float.floatToRawIntBits(p[i].z);
                v[o + 3] = -1;
                v[o + 4] = Float.floatToRawIntBits(sprite.getU(q[i * 5 + 3] * 16.0));
                v[o + 5] = Float.floatToRawIntBits(sprite.getV(q[i * 5 + 4] * 16.0));
                v[o + 7] = normal;
            }
            quads.add(new BakedQuad(v, -1, Direction.getNearest(n.x, n.y, n.z), sprite, true));
        }
        return new Baked(quads, sprite);
    }

    private record Baked(List<BakedQuad> quads, TextureAtlasSprite sprite) implements BakedModel {
        @Override
        public List<BakedQuad> getQuads(BlockState state, Direction side, RandomSource random) {
            return side == null ? quads : List.of();
        }

        @Override
        public boolean useAmbientOcclusion() {
            return false;
        }

        @Override
        public boolean isGui3d() {
            return true;
        }

        @Override
        public boolean usesBlockLight() {
            return true;
        }

        @Override
        public boolean isCustomRenderer() {
            return false;
        }

        @Override
        public TextureAtlasSprite getParticleIcon() {
            return sprite;
        }

        @Override
        public ItemTransforms getTransforms() {
            return ItemTransforms.NO_TRANSFORMS;
        }

        @Override
        public ItemOverrides getOverrides() {
            return ItemOverrides.EMPTY;
        }
    }
}
