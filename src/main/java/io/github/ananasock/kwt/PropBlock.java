package io.github.ananasock.kwt;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** One cell of a generated prop model. The model is authored facing north and rotated by the blockstate. */
public class PropBlock extends HorizontalDirectionalBlock {
    private final VoxelShape[] shapes = new VoxelShape[4];

    public PropBlock(Properties properties, SceneIndex.BlockDef def) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH));
        for (int turns = 0; turns < 4; turns++) {
            shapes[turns] = buildShape(def.shape, turns);
        }
    }

    private static VoxelShape buildShape(float[][] boxes, int quarterTurns) {
        if (boxes == null || boxes.length == 0) return Shapes.block();
        VoxelShape shape = Shapes.empty();
        for (float[] b : boxes) {
            double x1 = b[0], z1 = b[2], x2 = b[3], z2 = b[5];
            // Same sense as a blockstate "y": 90 rotation: north (-z) turns to east (+x).
            for (int i = 0; i < quarterTurns; i++) {
                double nx1 = 16 - z2, nx2 = 16 - z1, nz1 = x1, nz2 = x2;
                x1 = nx1;
                x2 = nx2;
                z1 = nz1;
                z2 = nz2;
            }
            shape = Shapes.or(shape, Block.box(x1, b[1], z1, x2, b[4], z2));
        }
        return shape.optimize();
    }

    private static int turns(Direction facing) {
        return switch (facing) {
            case EAST -> 1;
            case SOUTH -> 2;
            case WEST -> 3;
            default -> 0;
        };
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite());
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        // Guard against lookups made while the base constructor is still running.
        if (shapes == null) return Shapes.block();
        VoxelShape shape = shapes[turns(state.getValue(FACING))];
        return shape == null ? Shapes.block() : shape;
    }

    @Override
    public boolean propagatesSkylightDown(BlockState state, BlockGetter level, BlockPos pos) {
        return true;
    }
}
