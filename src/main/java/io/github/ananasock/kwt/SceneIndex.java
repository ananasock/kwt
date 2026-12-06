package io.github.ananasock.kwt;

import com.google.gson.Gson;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

/** Mirror of kwt_index.json, which tools/build_scene.py writes next to the generated assets. */
public final class SceneIndex {
    public static final class BlockDef {
        public String id;
        public int light = 0;
        public boolean emissive = false;
        public boolean solid = false;
        public boolean collide = true;
        public boolean hidden = false;
        public String layer = "cutout";
        public String sound = "wood";
        /** Boxes in model pixels (0..16), authored for facing=north. Null means a full cube. */
        public float[][] shape;
    }

    public static final class Shot {
        public String name;
        /** Camera (eye) position. */
        public double[] pos;
        public float yaw;
        public float pitch;
        /** Vertical field of view in degrees. */
        public double fov = 70;
        public double gamma = -1;
        public int[] size;
        public String[] pre = new String[0];
    }

    /** Shader spotlight, see client/Flashlight.java. Position in world blocks, cone half-angles in degrees. */
    public static final class Spot {
        public double[] pos;
        public float[] dir;
        public float[] color = {1, 1, 1};
        public float intensity = 40;
        public float range = 10;
        public float inner = 22;
        public float outer = 42;
    }

    public List<BlockDef> blocks = new ArrayList<>();
    public List<Shot> shots = new ArrayList<>();
    public List<Spot> spots = new ArrayList<>();

    public static SceneIndex load() {
        try (InputStream in = SceneIndex.class.getResourceAsStream("/kwt_index.json")) {
            if (in == null) {
                KwtMod.LOGGER.warn("kwt_index.json is missing, no props registered");
                return new SceneIndex();
            }
            try (Reader reader = new InputStreamReader(in, StandardCharsets.UTF_8)) {
                SceneIndex index = new Gson().fromJson(reader, SceneIndex.class);
                return index == null ? new SceneIndex() : index;
            }
        } catch (Exception e) {
            throw new RuntimeException("Failed to read kwt_index.json", e);
        }
    }

    public Shot shot(String name) {
        for (Shot shot : shots) {
            if (shot.name.equals(name)) return shot;
        }
        return null;
    }
}
