import org.objectweb.asm.Opcodes;
import org.objectweb.asm.tree.*;

/** Registers the Animator setting and makes newly created keys honour it. */
final class SettingsPatch implements Opcodes {
    private static final String ANIM = "mchorse/blockbuster/client/gui/dashboard/panels/recording_editor/animator/";
    private static final String POSES = ANIM + "PoseKeyframes";
    private static final String SETTINGS = ANIM + "AnimatorSettings";
    private static final String BUILDER = "mchorse/mclib/config/ConfigBuilder";
    private static final String VALUE = "mchorse/mclib/config/values/ValueBoolean";

    static void apply(ClassNode node) {
        if (node.name.equals("mchorse/blockbuster/Blockbuster")) registerSetting(node);
        else if (node.name.equals(POSES)) hookNewKeys(node);
    }

    private static void registerSetting(ClassNode node) {
        for (MethodNode m : node.methods) {
            if (!m.name.equals("onConfigRegister")) continue;
            for (AbstractInsnNode n : m.instructions.toArray()) {
                if (!(n instanceof FieldInsnNode)) continue;
                FieldInsnNode f = (FieldInsnNode) n;
                if (f.getOpcode() != PUTSTATIC || !f.name.equals("generalFirstTime")) continue;
                InsnList add = new InsnList();
                add.add(new VarInsnNode(ALOAD, 2)); // the ConfigBuilder, already inside the "general" category
                add.add(new LdcInsnNode("animator_spline_default"));
                add.add(new InsnNode(ICONST_1));
                add.add(new MethodInsnNode(INVOKEVIRTUAL, BUILDER, "getBoolean", "(Ljava/lang/String;Z)L" + VALUE + ";", false));
                add.add(new MethodInsnNode(INVOKESTATIC, SETTINGS, "bindSpline", "(L" + VALUE + ";)V", false));
                m.instructions.insert(n, add);
                return;
            }
        }
        throw new IllegalStateException("Blockbuster general settings hook not found");
    }

    private static void hookNewKeys(ClassNode node) {
        boolean hooked = false;
        for (MethodNode m : node.methods) {
            if (!m.name.equals("ensureKey") || !m.desc.contains("$Sink;")) continue;
            for (AbstractInsnNode n : m.instructions.toArray()) {
                if (!(n instanceof MethodInsnNode)) continue;
                MethodInsnNode call = (MethodInsnNode) n;
                if (call.getOpcode() != INVOKESTATIC || !call.owner.equals(POSES)
                        || !(call.name.equals("split") || call.name.equals("create"))) continue;
                InsnList after = new InsnList();
                after.add(new VarInsnNode(ALOAD, 0)); // record
                after.add(new VarInsnNode(ALOAD, 4)); // sink
                after.add(new MethodInsnNode(INVOKESTATIC, SETTINGS, "fresh",
                        "(L" + POSES + "$Key;Lmchorse/blockbuster/recording/data/Record;L" + POSES + "$Sink;)L" + POSES + "$Key;", false));
                m.instructions.insert(n, after);
                hooked = true;
            }
        }
        if (!hooked) throw new IllegalStateException("PoseKeyframes.ensureKey hooks not found");
    }
}
