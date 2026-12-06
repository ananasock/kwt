import org.objectweb.asm.Opcodes;
import org.objectweb.asm.tree.AbstractInsnNode;
import org.objectweb.asm.tree.ClassNode;
import org.objectweb.asm.tree.InsnList;
import org.objectweb.asm.tree.MethodInsnNode;
import org.objectweb.asm.tree.MethodNode;
import org.objectweb.asm.tree.VarInsnNode;

/** Build-time ASM patch for the Blockbuster recording timeline. */
public final class TimelinePatch implements Opcodes {
    private static final String TIMELINE = "mchorse/blockbuster/client/gui/dashboard/panels/recording_editor/GuiRecordTimeline";
    private static final String CONTEXT = "mchorse/mclib/client/gui/framework/elements/utils/GuiContext";
    private static final String OVERLAY = "mchorse/blockbuster/client/gui/dashboard/panels/recording_editor/animator/TimelineOverlay";
    private static final String DRAW_DESCRIPTOR = "(L" + CONTEXT + ";)V";

    private TimelinePatch() {
    }

    public static void apply(ClassNode node) {
        if (node == null || !TIMELINE.equals(node.name)) {
            return;
        }

        for (MethodNode method : node.methods) {
            if (!"draw".equals(method.name) || !DRAW_DESCRIPTOR.equals(method.desc)
                    || hasOverlayCall(method)) {
                continue;
            }

            for (AbstractInsnNode instruction : method.instructions.toArray()) {
                if (instruction.getOpcode() != RETURN) {
                    continue;
                }

                InsnList hook = new InsnList();
                hook.add(new VarInsnNode(ALOAD, 0));
                hook.add(new VarInsnNode(ALOAD, 1));
                hook.add(new MethodInsnNode(INVOKESTATIC, OVERLAY, "draw",
                        "(Lmchorse/blockbuster/client/gui/dashboard/panels/recording_editor/GuiRecordTimeline;L"
                                + CONTEXT + ";)V", false));
                method.instructions.insertBefore(instruction, hook);
                method.maxStack = Math.max(method.maxStack, 2);
            }
        }
    }

    private static boolean hasOverlayCall(MethodNode method) {
        for (AbstractInsnNode instruction : method.instructions) {
            if (instruction instanceof MethodInsnNode) {
                MethodInsnNode call = (MethodInsnNode) instruction;
                if (INVOKESTATIC == call.getOpcode() && OVERLAY.equals(call.owner)
                        && "draw".equals(call.name)) {
                    return true;
                }
            }
        }
        return false;
    }
}
