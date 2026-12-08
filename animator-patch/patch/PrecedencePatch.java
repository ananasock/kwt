import org.objectweb.asm.Opcodes;
import org.objectweb.asm.tree.*;

final class PrecedencePatch implements Opcodes {
    private static final String ROOT="mchorse/blockbuster/client/gui/dashboard/panels/recording_editor/";
    private static final String ANIM=ROOT+"animator/", POSES=ANIM+"PoseKeyframes", FIX=ANIM+"PosePrecedence";
    static void apply(ClassNode n) {
        if(n.name.equals(POSES)) for(MethodNode m:n.methods) {
            if(m.name.equals("resolve")) {
                m.instructions.clear();m.tryCatchBlocks.clear();if(m.localVariables!=null)m.localVariables.clear();
                m.instructions.add(new VarInsnNode(ALOAD,0));
                m.instructions.add(new VarInsnNode(ALOAD,1));
                m.instructions.add(new VarInsnNode(ILOAD,2));
                m.instructions.add(new MethodInsnNode(INVOKESTATIC,FIX,"resolve",m.desc,false));
                m.instructions.add(new InsnNode(ARETURN));
            }
            if(m.name.equals("setTransition") && m.desc.contains("$Sink;")) {
                InsnList l=new InsnList();
                l.add(new VarInsnNode(ALOAD,0));l.add(new VarInsnNode(ALOAD,1));
                l.add(new VarInsnNode(ILOAD,2));l.add(new VarInsnNode(ILOAD,3));
                l.add(new MethodInsnNode(INVOKESTATIC,FIX,"safeDuration",
                    "(Lmchorse/blockbuster/recording/data/Record;L"+POSES+"$Key;II)I",false));
                l.add(new VarInsnNode(ISTORE,3));m.instructions.insert(l);
            }
        }
        if(n.name.equals(ANIM+"GuiAnimatorPanel")) {
            for(FieldNode f:n.fields) if(f.name.equals("key")) f.access &= ~ACC_PRIVATE;
            for(MethodNode m:n.methods) if(m.name.equals("beginEdit")) {
                for(AbstractInsnNode k:m.instructions.toArray()) if(k.getOpcode()==IRETURN) {
                    // Only claim ownership after the edit limb was successfully bound.
                    LabelNode skip=new LabelNode();
                    InsnList l=new InsnList();l.add(new InsnNode(DUP));l.add(new JumpInsnNode(IFEQ,skip));
                    l.add(new VarInsnNode(ALOAD,0));l.add(new MethodInsnNode(INVOKESTATIC,FIX,"ownsPose","(L"+n.name+";)V",false));l.add(skip);
                    m.instructions.insertBefore(k,l);
                }
            }
        }
        if(n.name.equals(ROOT+"GuiRecordTimeline")) for(MethodNode m:n.methods) {
            if(!m.name.equals("releaseMorphActionTimeHandle"))continue;
            for(AbstractInsnNode k:m.instructions) if(k instanceof MethodInsnNode) {
                MethodInsnNode c=(MethodInsnNode)k;
                if(c.name.equals("editAction") && c.owner.endsWith("/ServerHandlerActionsChange")) {
                    c.owner=FIX;c.name="writeHandle";
                }
            }
        }
    }
}
