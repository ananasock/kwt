import org.objectweb.asm.Opcodes;
import org.objectweb.asm.tree.*;

final class ToolsPatch implements Opcodes {
    private static final String PREFIX = "mchorse/blockbuster/client/gui/dashboard/panels/recording_editor/animator/";

    static void apply(ClassNode node) {
        if (!node.name.equals(PREFIX + "GuiAnimatorPanel")) return;
        for (FieldNode f : node.fields) if (f.name.equals("limb") || f.name.equals("listed")) f.access &= ~ACC_PRIVATE;
        for (MethodNode m : node.methods) {
            if (java.util.Arrays.asList("getPart", "getEditMorph", "selectedPart", "bodyLimb", "parts", "beginEdit",
                    "partEntry", "updateEditor").contains(m.name)) m.access &= ~ACC_PRIVATE;
        }
        for (MethodNode m : node.methods) {
            if (m.name.equals("resize") || m.name.equals("updateAttachButtons")) {
                for (AbstractInsnNode op : m.instructions.toArray()) if (op.getOpcode()==RETURN) {
                    InsnList hook=new InsnList();
                    hook.add(new VarInsnNode(ALOAD,0));
                    hook.add(new MethodInsnNode(INVOKESTATIC,PREFIX+"AttachmentTransfer","sizeControls","(L"+node.name+";)V",false));
                    m.instructions.insertBefore(op,hook);
                }
            }
            if (m.name.equals("drawOverlay")) {
                // The old hint and duplicate tick counter overlap numeric inputs.
                boolean hidden = false;
                for (AbstractInsnNode n : m.instructions.toArray()) {
                    if (n instanceof LdcInsnNode) {
                        Object c = ((LdcInsnNode)n).cst;
                        String prefix="blockbuster.gui.record_editor.animator.status.";
                        if (c instanceof String && ((String)c).startsWith(prefix)) {
                            ((LdcInsnNode)n).cst="blockbuster.animator.state."+((String)c).substring(prefix.length());
                        }
                        if ("blockbuster.gui.record_editor.animator.hint".equals(c)
                                || "blockbuster.gui.record_editor.animator.tick".equals(c)) hidden = true;
                    }
                    if (hidden && n instanceof MethodInsnNode && ((MethodInsnNode)n).name.equals("func_175063_a")) {
                        MethodInsnNode draw = (MethodInsnNode)n;
                        m.instructions.set(n, new MethodInsnNode(INVOKESTATIC, PREFIX + "AnimatorTools",
                            "skipDuplicate", "(Lnet/minecraft/client/gui/FontRenderer;Ljava/lang/String;FFI)I", false));
                        hidden = false;
                    }
                    if (n.getOpcode() == RETURN) {
                        InsnList status = new InsnList();
                        status.add(new VarInsnNode(ALOAD, 0));
                        status.add(new MethodInsnNode(INVOKESTATIC, PREFIX + "AnimatorTools", "showNotice",
                            "(L" + node.name + ";)V", false));
                        m.instructions.insertBefore(n, status);
                    }
                }
            }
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
