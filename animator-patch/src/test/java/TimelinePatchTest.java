import org.junit.Test;
import org.objectweb.asm.Opcodes;
import org.objectweb.asm.tree.AbstractInsnNode;
import org.objectweb.asm.tree.ClassNode;
import org.objectweb.asm.tree.InsnNode;
import org.objectweb.asm.tree.MethodInsnNode;
import org.objectweb.asm.tree.MethodNode;

import static org.junit.Assert.assertEquals;

public class TimelinePatchTest {
    private static final String TIMELINE = "mchorse/blockbuster/client/gui/dashboard/panels/recording_editor/GuiRecordTimeline";
    private static final String DRAW = "(Lmchorse/mclib/client/gui/framework/elements/utils/GuiContext;)V";
    private static final String OVERLAY = "mchorse/blockbuster/client/gui/dashboard/panels/recording_editor/animator/TimelineOverlay";

    @Test
    public void instrumentsOnlyTheTimelineDrawAndIsIdempotent() {
        ClassNode node = new ClassNode(Opcodes.ASM9);
        node.name = TIMELINE;
        MethodNode draw = method("draw", DRAW);
        draw.instructions.add(new InsnNode(Opcodes.RETURN));
        node.methods.add(draw);
        MethodNode other = method("mouseClicked", "()V");
        other.instructions.add(new InsnNode(Opcodes.RETURN));
        node.methods.add(other);

        TimelinePatch.apply(node);
        TimelinePatch.apply(node);

        assertEquals(1, countOverlayCalls(draw));
        assertEquals(0, countOverlayCalls(other));
    }

    @Test
    public void leavesUnrelatedModesUntouched() {
        ClassNode node = new ClassNode(Opcodes.ASM9);
        node.name = "mchorse/blockbuster/client/gui/dashboard/panels/recording_editor/GuiRecordTimeline$Selection";
        MethodNode draw = method("draw", DRAW);
        draw.instructions.add(new InsnNode(Opcodes.RETURN));
        node.methods.add(draw);

        TimelinePatch.apply(node);

        assertEquals(0, countOverlayCalls(draw));
    }

    private static MethodNode method(String name, String descriptor) {
        return new MethodNode(Opcodes.ASM9, Opcodes.ACC_PUBLIC, name, descriptor, null, null);
    }

    private static int countOverlayCalls(MethodNode method) {
        int calls = 0;
        for (AbstractInsnNode instruction : method.instructions) {
            if (instruction instanceof MethodInsnNode) {
                MethodInsnNode call = (MethodInsnNode) instruction;
                if (OVERLAY.equals(call.owner) && "draw".equals(call.name)) {
                    calls++;
                }
            }
        }
        return calls;
    }
}
