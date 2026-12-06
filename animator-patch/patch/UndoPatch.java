import java.util.Iterator;

import org.objectweb.asm.Opcodes;
import org.objectweb.asm.tree.AbstractInsnNode;
import org.objectweb.asm.tree.ClassNode;
import org.objectweb.asm.tree.FieldInsnNode;
import org.objectweb.asm.tree.FrameNode;
import org.objectweb.asm.tree.InsnList;
import org.objectweb.asm.tree.InsnNode;
import org.objectweb.asm.tree.JumpInsnNode;
import org.objectweb.asm.tree.LabelNode;
import org.objectweb.asm.tree.LdcInsnNode;
import org.objectweb.asm.tree.MethodInsnNode;
import org.objectweb.asm.tree.MethodNode;
import org.objectweb.asm.tree.VarInsnNode;

/** Build-time hooks for undo/redo in Blockbuster's original animator panel. */
public final class UndoPatch implements Opcodes {
    private static final String PANEL = "mchorse/blockbuster/client/gui/dashboard/panels/recording_editor/animator/GuiAnimatorPanel";
    private static final String CONTEXT = "mchorse/mclib/client/gui/framework/elements/utils/GuiContext";
    private static final String HISTORY = "mchorse/blockbuster/client/gui/dashboard/panels/recording_editor/animator/UndoHistory";
    private static final String MARKER = "$undoPatch$installed";

    private UndoPatch() {}

    /** Safe to call on every original class; only the animator panel is changed. */
    public static void apply(ClassNode node) {
        if (node != null && node.name.endsWith("/recording_editor/GuiRecordTimeline")) {
            for (MethodNode m : node.methods) {
                if (java.util.Arrays.asList("moveSelectionTo", "releaseMorphActionTimeHandle", "cutActions",
                        "pasteActions", "dupeActions", "removeActions", "createAction").contains(m.name)) {
                    batch(m, true);
                }
            }
        }
        if (node == null || !PANEL.equals(node.name) || hasMethod(node, MARKER, "()V")) return;

        MethodNode keyTyped = method(node, "keyTyped", "(L" + CONTEXT + ";)Z");
        if (keyTyped != null) hookKeyTyped(keyTyped);

        MethodNode beginEdit = method(node, "beginEdit", "()Z");
        if (beginEdit != null) {
            before(beginEdit, "pose");
            finishReturns(beginEdit);
        }

        hookBeforeAndAfter(node, "setTransition", "(I)V", "transition");
        for (MethodNode m : node.methods) {
            if (java.util.Arrays.asList("removeKey", "insertKey", "pastePose", "onPicked", "detachPart").contains(m.name)) batch(m, false);
        }

        MethodNode changed = method(node, "onPoseChanged", "()V");
        if (changed != null) finishReturns(changed);

        for (MethodNode method : node.methods) {
            hookInterpolationWrites(method);
        }

        MethodNode marker = new MethodNode(ACC_PRIVATE | ACC_STATIC | ACC_SYNTHETIC, MARKER, "()V", null, null);
        marker.instructions.add(new InsnNode(RETURN));
        node.methods.add(marker);
    }

    private static void batch(MethodNode m, boolean timeline) {
        String type = timeline ? PANEL.substring(0, PANEL.lastIndexOf("/animator/")) + "/GuiRecordTimeline" : PANEL;
        String sig = "(L" + type + ";)V";
        InsnList start = new InsnList();
        start.add(new VarInsnNode(ALOAD, 0));
        start.add(new MethodInsnNode(INVOKESTATIC, HISTORY, "beginBatch", sig, false));
        for (AbstractInsnNode ins : m.instructions.toArray()) {
            if (ins.getOpcode() >= IRETURN && ins.getOpcode() <= RETURN) {
                InsnList end = new InsnList();
                end.add(new VarInsnNode(ALOAD, 0));
                end.add(new MethodInsnNode(INVOKESTATIC, HISTORY, "endBatch", sig, false));
                m.instructions.insertBefore(ins, end);
            }
        }
        m.instructions.insert(start);
    }

    private static void hookKeyTyped(MethodNode method) {
        LabelNode continueOriginal = new LabelNode();
        InsnList code = new InsnList();
        code.add(new VarInsnNode(ALOAD, 0));
        code.add(new VarInsnNode(ALOAD, 1));
        code.add(new MethodInsnNode(INVOKESTATIC, HISTORY, "handleKeyTyped", "(L" + PANEL + ";L" + CONTEXT + ";)Z", false));
        code.add(new JumpInsnNode(IFEQ, continueOriginal));
        code.add(new InsnNode(ICONST_1));
        code.add(new InsnNode(IRETURN));
        code.add(continueOriginal);
        code.add(new FrameNode(F_SAME, 0, null, 0, null));
        method.instructions.insert(code);
        method.maxStack = Math.max(method.maxStack, 2);
    }

    private static void hookBeforeAndAfter(ClassNode node, String name, String descriptor, String group) {
        MethodNode method = method(node, name, descriptor);
        if (method == null) return;
        before(method, group);
        finishReturns(method);
    }

    private static void before(MethodNode method, String group) {
        InsnList code = new InsnList();
        code.add(new VarInsnNode(ALOAD, 0));
        code.add(new LdcInsnNode(group));
        code.add(new MethodInsnNode(INVOKESTATIC, HISTORY, "before", "(L" + PANEL + ";Ljava/lang/String;)V", false));
        method.instructions.insert(code);
        method.maxStack = Math.max(method.maxStack, 2);
    }

    private static void finishReturns(MethodNode method) {
        boolean inserted = false;
        Iterator<AbstractInsnNode> instructions = method.instructions.iterator();
        while (instructions.hasNext()) {
            AbstractInsnNode instruction = instructions.next();
            int opcode = instruction.getOpcode();
            if (opcode == RETURN || opcode == IRETURN || opcode == ARETURN) {
                InsnList code = new InsnList();
                code.add(new VarInsnNode(ALOAD, 0));
                code.add(new MethodInsnNode(INVOKESTATIC, HISTORY, "finish", "(L" + PANEL + ";)V", false));
                method.instructions.insertBefore(instruction, code);
                inserted = true;
            }
        }
        if (inserted) method.maxStack = Math.max(method.maxStack, 2);
    }

    private static void hookInterpolationWrites(MethodNode method) {
        for (AbstractInsnNode instruction = method.instructions.getFirst(); instruction != null; instruction = instruction.getNext()) {
            if (!(instruction instanceof FieldInsnNode)) continue;
            FieldInsnNode field = (FieldInsnNode) instruction;
            if (field.getOpcode() != PUTFIELD || !"interp".equals(field.name)) continue;

            InsnList code = new InsnList();
            code.add(new VarInsnNode(ALOAD, 0));
            code.add(new LdcInsnNode("interpolation"));
            code.add(new MethodInsnNode(INVOKESTATIC, HISTORY, "before", "(L" + PANEL + ";Ljava/lang/String;)V", false));
            method.instructions.insertBefore(instruction, code);
            method.maxStack = Math.max(method.maxStack, 4);
        }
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
