import org.objectweb.asm.Opcodes;
import org.objectweb.asm.tree.ClassNode;
import org.objectweb.asm.tree.InsnList;
import org.objectweb.asm.tree.InsnNode;
import org.objectweb.asm.tree.JumpInsnNode;
import org.objectweb.asm.tree.LabelNode;
import org.objectweb.asm.tree.MethodInsnNode;
import org.objectweb.asm.tree.MethodNode;
import org.objectweb.asm.tree.VarInsnNode;
import org.objectweb.asm.tree.FieldInsnNode;

/** Offline hooks for the masked Animator layer workflow. */
public final class LayerPatch implements Opcodes {
    private static final String PANEL = "mchorse/blockbuster/client/gui/dashboard/panels/recording_editor/animator/GuiAnimatorPanel";
    private static final String CONTEXT = "mchorse/mclib/client/gui/framework/elements/utils/GuiContext";
    private static final String TOOL = "mchorse/blockbuster/client/gui/dashboard/panels/recording_editor/animator/LayerTools";
    private static final String MARKER = "$layerPatch$installed";

    private LayerPatch() {}

    /** Safe to call for every original class; only the Animator panel is changed. */
    public static void apply(ClassNode node) {
        if (node == null || !PANEL.equals(node.name) || hasMethod(node, MARKER, "()V")) return;

        MethodNode keyTyped = method(node, "keyTyped", "(L" + CONTEXT + ";)Z");
        MethodNode onShow = method(node, "onShow", "()V");
        if (keyTyped == null || onShow == null) {
            throw new IllegalStateException("Animator layer hooks not found in " + node.name);
        }

        for (MethodNode m : node.methods) if (m.name.equals("getBaseMorph")) m.access &= ~ACC_PRIVATE;
        hookKeyTyped(keyTyped);
        InsnList show = new InsnList();
        show.add(new VarInsnNode(ALOAD, 0));
        show.add(new MethodInsnNode(INVOKESTATIC, TOOL, "onShow", "(L" + PANEL + ";)V", false));
        onShow.instructions.insert(show);

        MethodNode marker = new MethodNode(ACC_PRIVATE | ACC_STATIC | ACC_SYNTHETIC, MARKER, "()V", null, null);
        marker.instructions.add(new InsnNode(RETURN));
        node.methods.add(marker);
    }

    private static void hookKeyTyped(MethodNode method) {
        LabelNode continueOriginal = new LabelNode();
        InsnList code = new InsnList();
        code.add(new VarInsnNode(ALOAD, 0));
        code.add(new VarInsnNode(ALOAD, 1));
        code.add(new VarInsnNode(ALOAD, 0));
        code.add(new FieldInsnNode(GETFIELD, PANEL, "limb", "Ljava/lang/String;"));
        code.add(new VarInsnNode(ALOAD, 0));
        code.add(new FieldInsnNode(GETFIELD, PANEL, "tick", "I"));
        code.add(new MethodInsnNode(INVOKESTATIC, TOOL, "handleKeyTyped",
            "(L" + PANEL + ";L" + CONTEXT + ";Ljava/lang/String;I)Z", false));
        code.add(new JumpInsnNode(IFEQ, continueOriginal));
        code.add(new InsnNode(ICONST_1));
        code.add(new InsnNode(IRETURN));
        code.add(continueOriginal);
        method.instructions.insert(code);
    }

    private static MethodNode method(ClassNode node, String name, String descriptor) {
        for (MethodNode method : node.methods) {
            if (name.equals(method.name) && descriptor.equals(method.desc)) return method;
        }
        return null;
    }

    private static boolean hasMethod(ClassNode node, String name, String descriptor) {
        return method(node, name, descriptor) != null;
    }
}
