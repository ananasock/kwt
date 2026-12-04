package io.github.ananasock.kwt;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.itemgroup.v1.FabricItemGroup;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class KwtMod implements ModInitializer {
    public static final String MOD_ID = "kwt";
    public static final Logger LOGGER = LoggerFactory.getLogger(MOD_ID);
    public static final ResourceLocation CAMERA_PACKET = new ResourceLocation(MOD_ID, "camera");

    public static SceneIndex INDEX = new SceneIndex();
    public static final Map<String, Block> BLOCKS = new LinkedHashMap<>();
    private static final List<Item> TAB_ITEMS = new ArrayList<>();

    @Override
    public void onInitialize() {
        INDEX = SceneIndex.load();
        for (SceneIndex.BlockDef def : INDEX.blocks) {
            BlockBehaviour.Properties props = BlockBehaviour.Properties.of()
                    .strength(0.4f)
                    .sound(soundOf(def.sound))
                    .lightLevel(state -> def.light);
            if (def.emissive) props.emissiveRendering((state, level, pos) -> true);
            Block block;
            if (def.solid) {
                block = new Block(props);
            } else {
                props.noOcclusion();
                if (!def.collide) props.noCollission();
                block = new PropBlock(props, def);
            }
            ResourceLocation id = new ResourceLocation(MOD_ID, def.id);
            Registry.register(BuiltInRegistries.BLOCK, id, block);
            Item item = Registry.register(BuiltInRegistries.ITEM, id, new BlockItem(block, new Item.Properties()));
            BLOCKS.put(def.id, block);
            if (!def.hidden) TAB_ITEMS.add(item);
        }
        LOGGER.info("Registered {} scene blocks, {} camera shots", BLOCKS.size(), INDEX.shots.size());

        Registry.register(BuiltInRegistries.CREATIVE_MODE_TAB, new ResourceLocation(MOD_ID, "props"),
                FabricItemGroup.builder()
                        .title(Component.translatable("itemGroup.kwt.props"))
                        .icon(() -> new ItemStack(TAB_ITEMS.isEmpty() ? Items.PAINTING : TAB_ITEMS.get(0)))
                        .displayItems((params, output) -> TAB_ITEMS.forEach(output::accept))
                        .build());

        CommandRegistrationCallback.EVENT.register(
                (dispatcher, registryAccess, environment) -> KwtCommands.register(dispatcher));
    }

    private static SoundType soundOf(String name) {
        if (name == null) return SoundType.WOOD;
        return switch (name) {
            case "stone" -> SoundType.STONE;
            case "wool" -> SoundType.WOOL;
            case "metal" -> SoundType.METAL;
            case "glass" -> SoundType.GLASS;
            default -> SoundType.WOOD;
        };
    }
}
