import java.nio.file.*;
import java.util.*;
import java.util.jar.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/** Only extract and rewrite the two editor classes; upstream resources stay byte-identical. */
public class Patch implements Opcodes {
    static final String EDIT = "mchorse/blockbuster/client/gui/dashboard/panels/recording_editor/";
    static final String PANEL = EDIT + "animator/GuiAnimatorPanel", TIMELINE = EDIT + "GuiRecordTimeline";
    static final String EXT = EDIT + "animator/AnimatorTools", CTX = "mchorse/mclib/client/gui/framework/elements/utils/GuiContext";
    static ClassNode read(JarFile jar, String name) throws Exception {
        ClassNode c = new ClassNode();
        new ClassReader(jar.getInputStream(jar.getJarEntry(name + ".class"))).accept(c, 0);
        return c;
    }
    static MethodNode method(ClassNode c, String name) {
        return c.methods.stream().filter(m -> m.name.equals(name)).findFirst().orElseThrow(IllegalStateException::new);
    }
    static InsnList call(String owner, String fn, boolean context, String result) {
        InsnList i = new InsnList(); i.add(new VarInsnNode(ALOAD, 0));
        if (context) i.add(new VarInsnNode(ALOAD, 1));
        i.add(new MethodInsnNode(INVOKESTATIC, EXT, fn, "(L"+owner+";"+(context?"L"+CTX+";":"")+")"+result, false));
        return i;
    }
    static void onReturn(ClassNode c, String method, String fn, boolean context) {
        MethodNode m = method(c, method);
        for (AbstractInsnNode i : m.instructions.toArray())
            if (i.getOpcode()==RETURN) m.instructions.insertBefore(i, call(c.name, fn, context, "V"));
    }
    public static void main(String[] args) throws Exception {
        try (JarFile j = new JarFile(args[0])) {
            ClassNode p=read(j,PANEL), t=read(j,TIMELINE);
            Set<String> fields=new HashSet<>(Arrays.asList("record","tick","key","limb","listed","rebuild","dirty"));
            for (FieldNode f : p.fields) if (fields.contains(f.name)) f.access &= ~ACC_PRIVATE;
            for (String m : Arrays.asList("entity","getBaseMorph","selectedPart")) method(p,m).access &= ~ACC_PRIVATE;
            onReturn(p,"<init>","install",false);
            for (String m : Arrays.asList("beginEdit","removeKey","setTransition","lambda$new$4"))
                method(p,m).instructions.insert(call(PANEL,"beforeEdit",false,"V"));
            method(p,"onHide").instructions.insert(call(PANEL,"finish",false,"V"));
            onReturn(p,"draw","afterDraw",true);
            MethodNode k=method(p,"keyTyped"); InsnList head=call(PANEL,"shortcut",true,"Z");
            LabelNode pass=new LabelNode(); head.add(new JumpInsnNode(IFEQ,pass)); head.add(new InsnNode(ICONST_1)); head.add(new InsnNode(IRETURN));
            head.add(pass); head.add(new FrameNode(F_SAME,0,null,0,null)); k.instructions.insert(head);
            onReturn(t,"draw","ruler",true);
            onReturn(t,"refresh","refresh",false);
            for (ClassNode c : Arrays.asList(p,t)) {
                ClassWriter w=new ClassWriter(ClassWriter.COMPUTE_MAXS); c.accept(w);
                Path out=Paths.get(args[1],c.name+".class"); Files.createDirectories(out.getParent());Files.write(out,w.toByteArray());
            }
        }
    }
}
