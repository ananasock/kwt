package io.github.ananasock.kwt;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import java.util.Optional;
import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.commands.CommandFunction;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.GameType;

/** /kwt build | clear | pose &lt;name&gt; | shot &lt;name&gt; | free */
public final class KwtCommands {
    private KwtCommands() {
    }

    public static void register(CommandDispatcher<CommandSourceStack> dispatcher) {
        dispatcher.register(Commands.literal("kwt")
                .requires(source -> source.hasPermission(2))
                .then(Commands.literal("build").executes(c -> runFunction(c.getSource(), "build")))
                .then(Commands.literal("clear").executes(c -> runFunction(c.getSource(), "clear")))
                .then(Commands.literal("pose")
                        .then(Commands.argument("name", StringArgumentType.word())
                                .executes(c -> runFunction(c.getSource(),
                                        "pose/" + StringArgumentType.getString(c, "name")))))
                .then(Commands.literal("shot")
                        .then(Commands.argument("name", StringArgumentType.word())
                                .suggests((c, builder) -> SharedSuggestionProvider.suggest(
                                        KwtMod.INDEX.shots.stream().map(s -> s.name), builder))
                                .executes(c -> shot(c.getSource(), StringArgumentType.getString(c, "name")))))
                .then(Commands.literal("free").executes(c -> free(c.getSource()))));
    }

    private static int runFunction(CommandSourceStack source, String name) {
        MinecraftServer server = source.getServer();
        Optional<CommandFunction> function = server.getFunctions().get(new ResourceLocation(KwtMod.MOD_ID, name));
        if (function.isEmpty()) {
            source.sendFailure(Component.literal("Unknown function kwt:" + name));
            return 0;
        }
        int count = server.getFunctions().execute(function.get(), source.withSuppressedOutput().withPermission(2));
        source.sendSuccess(() -> Component.literal("kwt:" + name + " ran " + count + " commands"), true);
        return count;
    }

    private static int shot(CommandSourceStack source, String name) throws CommandSyntaxException {
        ServerPlayer player = source.getPlayerOrException();
        SceneIndex.Shot shot = KwtMod.INDEX.shot(name);
        if (shot == null) {
            source.sendFailure(Component.literal("Unknown shot " + name));
            return 0;
        }
        CommandSourceStack quiet = source.withSuppressedOutput().withPermission(2);
        for (String command : shot.pre) {
            source.getServer().getCommands().performPrefixedCommand(quiet, command);
        }
        player.setGameMode(GameType.SPECTATOR);
        player.teleportTo(source.getLevel(), shot.pos[0], shot.pos[1] - player.getEyeHeight(), shot.pos[2],
                shot.yaw, shot.pitch);
        sendCamera(player, shot.fov, shot.gamma, shot.key, shot.fill, shot.roll, shot.shift);
        source.sendSuccess(
                () -> Component.literal("Camera at shot " + name + " (F1 hides the HUD, /kwt free resets)"), false);
        return 1;
    }

    private static int free(CommandSourceStack source) throws CommandSyntaxException {
        ServerPlayer player = source.getPlayerOrException();
        player.setGameMode(GameType.CREATIVE);
        sendCamera(player, -1, -1, null, null, 0, null);
        return 1;
    }

    private static void sendCamera(ServerPlayer player, double fov, double gamma, float[] key, float[] fill,
            float roll, float[] shift) {
        FriendlyByteBuf buf = PacketByteBufs.create();
        buf.writeDouble(fov);
        buf.writeDouble(gamma);
        boolean lit = key != null && fill != null;
        for (int i = 0; i < 3; i++) buf.writeFloat(lit ? key[i] : Float.NaN);
        for (int i = 0; i < 3; i++) buf.writeFloat(lit ? fill[i] : 0f);
        buf.writeFloat(roll);
        buf.writeFloat(shift != null ? shift[0] : 0f);
        buf.writeFloat(shift != null ? shift[1] : 0f);
        ServerPlayNetworking.send(player, KwtMod.CAMERA_PACKET, buf);
    }
}
