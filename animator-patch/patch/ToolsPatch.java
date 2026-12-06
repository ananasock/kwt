import org.objectweb.asm.Opcodes;
import org.objectweb.asm.tree.*;

final class ToolsPatch implements Opcodes {
    private static final String PREFIX = "mchorse/blockbuster/client/gui/dashboard/panels/recording_editor/animator/";

    static void apply(ClassNode node) {
        if (!node.name.equals(PREFIX + "GuiAnimatorPanel")) return;
        for (MethodNode m : node.methods) {
            if (!m.name.equals("<init>")) continue;
            for (AbstractInsnNode op : m.instructions.toArray()) {
                if (op.getOpcode() != RETURN) continue;
                InsnList hook = new InsnList();
                hook.add(new VarInsnNode(ALOAD, 0));
                hook.add(new VarInsnNode(ALOAD, 1));
                hook.add(new MethodInsnNode(INVOKESTATIC, PREFIX + "AnimatorTools", "install",
                        "(L" + node.name + ";Lnet/minecraft/client/Minecraft;)V", false));
                m.instructions.insertBefore(op, hook);
            }
        }
    }
}
