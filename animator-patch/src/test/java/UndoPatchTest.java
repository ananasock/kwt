import java.io.InputStream;
import java.util.jar.JarFile;

import org.objectweb.asm.ClassReader;
import org.objectweb.asm.ClassWriter;
import org.objectweb.asm.Opcodes;
import org.objectweb.asm.tree.AbstractInsnNode;
import org.objectweb.asm.tree.ClassNode;
import org.objectweb.asm.tree.MethodInsnNode;
import org.objectweb.asm.tree.MethodNode;

/** Standalone smoke test: java UndoPatchTest <blockbuster.jar> */
public final class UndoPatchTest {
    private static final String TARGET = "mchorse/blockbuster/client/gui/dashboard/panels/recording_editor/animator/GuiAnimatorPanel";
    private static final String HISTORY = "mchorse/blockbuster/client/gui/dashboard/panels/recording_editor/animator/UndoHistory";

    public static void main(String[] args) throws Exception {
        if (args.length != 1) throw new IllegalArgumentException("Expected path to Blockbuster jar");
        ClassNode target = read(args[0], TARGET + ".class");
        UndoPatch.apply(target);
        assertCalls(target, "keyTyped", "handleKeyTyped");
        assertCalls(target, "beginEdit", "before");
        assertCalls(target, "beginEdit", "finish");
        assertCalls(target, "setTransition", "before");
        assertCalls(target, "removeKey", "before");
        assertCalls(target, "removeKey", "finish");
        assertCalls(target, "onPicked", "before");
        assertCalls(target, "detachPart", "before");
        assertCalls(target, "onPoseChanged", "finish");
        if (!hasMethod(target, "$undoPatch$installed")) throw new AssertionError("idempotency marker missing");

        int hookCount = countCalls(target, HISTORY, null);
        UndoPatch.apply(target);
        if (countCalls(target, HISTORY, null) != hookCount) throw new AssertionError("patch was not idempotent");

        ClassWriter writer = new ClassWriter(0);
        target.accept(writer);
        new ClassReader(writer.toByteArray());

        ClassNode unrelated = new ClassNode();
        unrelated.name = "unrelated/Example";
        UndoPatch.apply(unrelated);
        if (hasMethod(unrelated, "$undoPatch$installed")) throw new AssertionError("unrelated class was modified");
        System.out.println("UndoPatch transformation smoke test passed (" + hookCount + " helper calls)");
    }

    private static ClassNode read(String jarPath, String entry) throws Exception {
        try (JarFile jar = new JarFile(jarPath); InputStream stream = jar.getInputStream(jar.getJarEntry(entry))) {
            ClassNode node = new ClassNode(Opcodes.ASM9);
            new ClassReader(stream).accept(node, ClassReader.EXPAND_FRAMES);
            return node;
        }
    }

    private static void assertCalls(ClassNode node, String method, String name) {
        if (countCalls(node, method, name) == 0) throw new AssertionError("Missing " + name + " hook in " + method);
    }

    private static int countCalls(ClassNode node, String owner, String name) {
        int count = 0;
        for (MethodNode method : node.methods) {
            if (!"*".equals(owner) && !method.name.equals(owner)) continue;
            for (AbstractInsnNode instruction : method.instructions) {
                if (!(instruction instanceof MethodInsnNode)) continue;
                MethodInsnNode call = (MethodInsnNode) instruction;
                if (HISTORY.equals(call.owner) && (name == null || name.equals(call.name))) count++;
            }
        }
        return count;
    }

    private static boolean hasMethod(ClassNode node, String name) {
        for (MethodNode method : node.methods) if (name.equals(method.name)) return true;
        return false;
    }
}
