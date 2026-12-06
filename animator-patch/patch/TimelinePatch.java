import org.objectweb.asm.Opcodes;
import org.objectweb.asm.tree.*;

public final class TimelinePatch implements Opcodes {
    private static final String ROOT = "mchorse/blockbuster/client/gui/dashboard/panels/recording_editor/";
    private static final String TIMELINE = ROOT + "GuiRecordTimeline";
    private static final String PANEL = ROOT + "GuiRecordingEditorPanel";
    private static final String ANIM = ROOT + "animator/GuiAnimatorPanel";
    private static final String EDITOR = ROOT + "animator/TimelineEditor";
    private static final String CONTEXT = "Lmchorse/mclib/client/gui/framework/elements/utils/GuiContext;";

    public static void apply(ClassNode node) {
        if (node.name.equals(TIMELINE)) {
            for (MethodNode m : node.methods) {
                if (m.name.equals("reset") || m.name.equals("refresh")) hook(m, TIMELINE, "invalidate", true);
                if (m.name.equals("draw") || m.name.equals("mouseClicked") || m.name.equals("mouseScrolled") || m.name.equals("mouseReleased")) {
                    dispatch(m, TIMELINE, "active", CONTEXT);
                }
            }
            MethodNode key = inherited(node, "keyTyped", "(" + CONTEXT + ")Z", true);
            dispatch(key, TIMELINE, "active", CONTEXT);
        } else if (node.name.equals(PANEL)) {
            MethodNode resize = inherited(node, "resize", "()V", false);
            hook(resize, PANEL, "layout", false);
            for (MethodNode m : node.methods) {
                if (m.name.equals("open") || m.name.equals("toggleAnimator")) hook(m, PANEL, "relayout", false);
                if (m.name.equals("jumpToKey")) dispatch(m, PANEL, "active", "I");
            }
        } else if (node.name.equals(ANIM)) {
            for (MethodNode m : node.methods) if (m.name.equals("update")) hook(m, ANIM, "hideOldTransport", false);
        }
    }

    private static MethodNode inherited(ClassNode n, String name, String desc, boolean hasContext) {
        for (MethodNode m : n.methods) if (m.name.equals(name) && m.desc.equals(desc)) return m;
        MethodNode m = new MethodNode(ACC_PUBLIC, name, desc, null, null);
        m.instructions.add(new VarInsnNode(ALOAD, 0));
        if (hasContext) m.instructions.add(new VarInsnNode(ALOAD, 1));
        m.instructions.add(new MethodInsnNode(INVOKESPECIAL, n.superName, name, desc, false));
        m.instructions.add(new InsnNode(hasContext ? IRETURN : RETURN));
        n.methods.add(m);
        return m;
    }

    private static void dispatch(MethodNode m, String owner, String check, String arg) {
        LabelNode legacy = new LabelNode();
        InsnList h = new InsnList();
        h.add(new VarInsnNode(ALOAD, 0));
        h.add(new MethodInsnNode(INVOKESTATIC, EDITOR, check, "(L" + owner + ";)Z", false));
        h.add(new JumpInsnNode(IFEQ, legacy));
        h.add(new VarInsnNode(ALOAD, 0));
        h.add(new VarInsnNode(arg.equals("I") ? ILOAD : ALOAD, 1));
        boolean returns = m.desc.endsWith("Z");
        h.add(new MethodInsnNode(INVOKESTATIC, EDITOR, m.name, "(L" + owner + ";" + arg + ")" + (returns ? "Z" : "V"), false));
        h.add(new InsnNode(returns ? IRETURN : RETURN));
        h.add(legacy);
        m.instructions.insert(h);
    }

    private static void hook(MethodNode m, String owner, String name, boolean entry) {
        for (AbstractInsnNode ins : m.instructions.toArray()) {
            if (!entry && ins.getOpcode() != RETURN) continue;
            InsnList h = new InsnList();
            h.add(new VarInsnNode(ALOAD, 0));
            h.add(new MethodInsnNode(INVOKESTATIC, EDITOR, name, "(L" + owner + ";)V", false));
            m.instructions.insertBefore(ins, h);
            if (entry) break;
        }
    }
}
