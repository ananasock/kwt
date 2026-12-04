package io.github.ananasock.kwt.client;

import com.google.gson.Gson;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.mojang.blaze3d.platform.NativeImage;
import io.github.ananasock.kwt.KwtMod;
import io.github.ananasock.kwt.SceneIndex;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.CompletableFuture;
import java.util.stream.Stream;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.rendering.v1.WorldRenderEvents;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.server.IntegratedServer;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.Difficulty;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import org.lwjgl.glfw.GLFW;

/**
 * Development automation, active only when the KWT_JOBS environment variable names a directory.
 * It creates a fresh flat world, then runs the *.json jobs dropped into that directory in name order:
 * reload resources or data, run commands, move the camera and write screenshots. Each finished job
 * gets a "&lt;job&gt;.done" file. See tools/dev_client.sh and tools/shoot.py.
 */
public final class ShotService {
    private interface Step {
        boolean run(Minecraft mc) throws Exception;
    }

    private static final String WORLD = "kwt_dev";
    private static final Gson GSON = new Gson();
    private static final ArrayDeque<Step> QUEUE = new ArrayDeque<>();
    private static Path jobsDir;
    private static Path currentDone;
    private static long frames;
    private static int ticks;

    private ShotService() {
    }

    public static void init() {
        String dir = System.getenv("KWT_JOBS");
        if (dir == null || dir.isEmpty()) return;
        jobsDir = Path.of(dir);
        KwtMod.LOGGER.info("[kwt] shot service enabled, jobs dir {}", jobsDir);
        QUEUE.add(ShotService::waitTitle);
        QUEUE.add(ShotService::createWorld);
        QUEUE.add(ShotService::waitWorld);
        ClientTickEvents.END_CLIENT_TICK.register(ShotService::tick);
        WorldRenderEvents.END.register(context -> frames++);
    }

    private static void tick(Minecraft mc) {
        ticks++;
        try {
            while (!QUEUE.isEmpty()) {
                if (!QUEUE.peek().run(mc)) return;
                QUEUE.poll();
            }
            if (ticks % 10 == 0) pollJobs();
        } catch (Throwable t) {
            KwtMod.LOGGER.error("[kwt] shot service step failed", t);
            QUEUE.clear();
            finish("error: " + t);
        }
    }

    private static void finish(String status) {
        if (currentDone == null) return;
        try {
            Files.writeString(currentDone, status + "\n");
        } catch (IOException e) {
            KwtMod.LOGGER.error("[kwt] cannot write {}", currentDone, e);
        }
        KwtMod.LOGGER.info("[kwt] job finished: {} -> {}", currentDone.getFileName(), status);
        currentDone = null;
    }

    private static boolean waitTitle(Minecraft mc) {
        if (mc.getOverlay() != null) return false;
        if (mc.screen instanceof TitleScreen) return true;
        // First-launch onboarding screens would otherwise sit there forever.
        if (mc.screen != null && ticks % 100 == 0) mc.setScreen(new TitleScreen());
        return false;
    }

    private static boolean createWorld(Minecraft mc) throws IOException {
        Path dir = mc.gameDirectory.toPath().resolve("saves").resolve(WORLD);
        if (Files.exists(dir)) {
            try (Stream<Path> walk = Files.walk(dir)) {
                for (Path p : walk.sorted(Comparator.reverseOrder()).toList()) Files.delete(p);
            }
        }
        LevelSettings settings = new LevelSettings(WORLD, GameType.CREATIVE, false, Difficulty.PEACEFUL, true,
                new GameRules(), WorldDataConfiguration.DEFAULT);
        // Queued so the blocking world load runs from the main loop, like the Create World button.
        mc.tell(() -> mc.createWorldOpenFlows().createFreshLevel(WORLD, settings, new WorldOptions(0L, false, false),
                registries -> registries.registryOrThrow(Registries.WORLD_PRESET)
                        .getHolderOrThrow(WorldPresets.FLAT).value().createWorldDimensions()));
        return true;
    }

    private static boolean waitWorld(Minecraft mc) {
        if (mc.level == null || mc.player == null || mc.getSingleplayerServer() == null) return false;
        if (mc.screen != null) mc.setScreen(null);
        if (mc.player.tickCount < 40) return false;
        KwtMod.LOGGER.info("[kwt] world ready");
        return true;
    }

    private static void pollJobs() throws IOException {
        if (currentDone != null || !Files.isDirectory(jobsDir)) return;
        List<Path> files;
        try (Stream<Path> list = Files.list(jobsDir)) {
            files = list.filter(p -> p.getFileName().toString().endsWith(".json")).sorted().toList();
        }
        for (Path file : files) {
            Path done = file.resolveSibling(file.getFileName() + ".done");
            if (Files.exists(done)) continue;
            currentDone = done;
            KwtMod.LOGGER.info("[kwt] job {}", file.getFileName());
            enqueue(GSON.fromJson(Files.readString(file), JsonObject.class));
            return;
        }
    }

    private static boolean flag(JsonObject job, String key) {
        return job.has(key) && job.get(key).getAsBoolean();
    }

    private static void enqueue(JsonObject job) {
        if (flag(job, "reloadResources")) {
            CompletableFuture<?>[] future = new CompletableFuture<?>[1];
            QUEUE.add(mc -> {
                if (future[0] == null) {
                    future[0] = mc.reloadResourcePacks();
                    return false;
                }
                return future[0].isDone() && mc.getOverlay() == null;
            });
        }
        if (flag(job, "reloadData")) {
            CompletableFuture<?>[] future = new CompletableFuture<?>[1];
            QUEUE.add(mc -> {
                if (future[0] == null) {
                    IntegratedServer server = mc.getSingleplayerServer();
                    future[0] = server.submit(() -> server.reloadResources(server.getPackRepository().getSelectedIds()))
                            .thenCompose(f -> f);
                    return false;
                }
                return future[0].isDone();
            });
        }
        if (job.has("commands")) {
            List<String> commands = new ArrayList<>();
            for (JsonElement e : job.getAsJsonArray("commands")) commands.add(e.getAsString());
            QUEUE.add(serverCommands(commands, false));
        }
        if (job.has("shots")) {
            Path out = Path.of(job.has("out") ? job.get("out").getAsString() : "shots");
            for (JsonElement e : job.getAsJsonArray("shots")) {
                boolean preset = e.isJsonPrimitive();
                SceneIndex.Shot shot = preset ? KwtMod.INDEX.shot(e.getAsString()) : GSON.fromJson(e, SceneIndex.Shot.class);
                if (shot == null) throw new IllegalArgumentException("Unknown camera preset: " + e);
                addShot(shot, out, preset);
            }
        }
        boolean quit = flag(job, "quit");
        QUEUE.add(mc -> {
            finish("ok");
            if (quit) mc.stop();
            return true;
        });
    }

    private static Step serverCommands(List<String> commands, boolean requireSuccess) {
        CompletableFuture<?>[] future = new CompletableFuture<?>[1];
        return mc -> {
            if (future[0] == null) {
                IntegratedServer server = mc.getSingleplayerServer();
                future[0] = server.submit(() -> {
                    CommandSourceStack source = server.createCommandSourceStack().withSuppressedOutput();
                    for (String command : commands) {
                        int result = server.getCommands().performPrefixedCommand(source, command);
                        KwtMod.LOGGER.info("[kwt] /{} -> {}", command, result);
                        if (requireSuccess && result == 0) throw new IllegalStateException("Command failed: " + command);
                    }
                });
                return false;
            }
            if (!future[0].isDone()) return false;
            future[0].join();
            return true;
        };
    }

    private static void addShot(SceneIndex.Shot shot, Path out, boolean preset) {
        if (preset) {
            QUEUE.add(serverCommands(List.of("execute as @p at @s run kwt shot " + shot.name), true));
        } else {
            List<String> commands = new ArrayList<>(List.of(shot.pre));
            commands.add("gamemode spectator @p");
            commands.add(String.format(Locale.ROOT, "tp @p %.4f %.4f %.4f %.3f %.3f",
                    shot.pos[0], shot.pos[1] - 1.62, shot.pos[2], shot.yaw, shot.pitch));
            QUEUE.add(serverCommands(commands, false));
        }

        long[] startFrame = new long[1];
        long[] readyFrame = {-1};
        int[] waited = new int[1];
        QUEUE.add(mc -> {
            if (shot.size != null) GLFW.glfwSetWindowSize(mc.getWindow().getWindow(), shot.size[0], shot.size[1]);
            if (!preset) KwtClient.applyCamera(mc, shot.fov, shot.gamma, shot.roll, shot.key, shot.fill, shot);
            mc.options.hideGui = true;
            startFrame[0] = frames;
            return true;
        });
        QUEUE.add(mc -> {
            waited[0]++;
            boolean settled = waited[0] > 40 && frames - startFrame[0] > 6 && mc.levelRenderer.hasRenderedAllChunks();
            if (!settled) readyFrame[0] = -1;
            else if (readyFrame[0] < 0) readyFrame[0] = frames;
            if (!(settled && frames - readyFrame[0] >= 3)) {
                if (waited[0] >= 1200) throw new IllegalStateException("World did not settle for " + shot.name);
                return false;
            }
            if (preset) {
                var eye = mc.gameRenderer.getMainCamera().getPosition();
                if (!mc.player.isSpectator() || Math.abs(KwtClient.fovOverride - shot.fov) > .001
                        || eye.distanceToSqr(shot.pos[0], shot.pos[1], shot.pos[2]) > .0004) {
                    throw new IllegalStateException("Camera command did not reach " + shot.name + " (eye " + eye + ")");
                }
            }
            Files.createDirectories(out);
            Path file = out.resolve(shot.name + ".png");
            try (NativeImage image = Screenshot.takeScreenshot(mc.getMainRenderTarget())) {
                if (shot.size != null && (image.getWidth() != shot.size[0] || image.getHeight() != shot.size[1])) {
                    throw new IllegalStateException("Unexpected framebuffer size for " + shot.name);
                }
                image.writeToFile(file);
            }
            KwtMod.LOGGER.info("[kwt] shot {} -> {} ({} ticks, {} frames)", shot.name, file, waited[0],
                    frames - startFrame[0]);
            return true;
        });
    }
}
