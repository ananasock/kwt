package animatorpatch.timeline;

import org.objectweb.asm.ClassReader;
import org.objectweb.asm.ClassVisitor;
import org.objectweb.asm.ClassWriter;
import org.objectweb.asm.MethodVisitor;
import org.objectweb.asm.Opcodes;

public final class TimelineTransformer implements Opcodes {
    public static final String TARGET = "mchorse/blockbuster/client/gui/dashboard/panels/recording_editor/animator/GuiAnimatorPanel";
    public static final String DRAW_DESCRIPTOR = "(Lmchorse/mclib/client/gui/framework/elements/utils/GuiContext;)V";
    private static final String HELPER = "animatorpatch/timeline/TimelineOverlay";

    private TimelineTransformer() {
    }

    public static byte[] transform(String className, byte[] classBytes) {
        if (!TARGET.equals(className)) {
            return classBytes;
        }

        final boolean[] foundDraw = {false};
        final boolean[] foundCall = {false};
        ClassReader reader = new ClassReader(classBytes);
        ClassWriter writer = new ClassWriter(reader, ClassWriter.COMPUTE_MAXS);
        ClassVisitor visitor = new ClassVisitor(ASM5, writer) {
            @Override
            public MethodVisitor visitMethod(int access, String name, String descriptor, String signature, String[] exceptions) {
                MethodVisitor method = super.visitMethod(access, name, descriptor, signature, exceptions);
                if (!"draw".equals(name) || !DRAW_DESCRIPTOR.equals(descriptor)) {
                    return method;
                }

                foundDraw[0] = true;
                return new MethodVisitor(ASM5, method) {
                    @Override
                    public void visitMethodInsn(int opcode, String owner, String methodName, String methodDescriptor, boolean isInterface) {
                        if (INVOKESTATIC == opcode && HELPER.equals(owner) && "draw".equals(methodName)
                                && "(Ljava/lang/Object;)V".equals(methodDescriptor)) {
                            foundCall[0] = true;
                        }
                        super.visitMethodInsn(opcode, owner, methodName, methodDescriptor, isInterface);
                    }

                    @Override
                    public void visitInsn(int opcode) {
                        if (RETURN == opcode && !foundCall[0]) {
                            super.visitVarInsn(ALOAD, 0);
                            super.visitMethodInsn(INVOKESTATIC, HELPER, "draw", "(Ljava/lang/Object;)V", false);
                            foundCall[0] = true;
                        }
                        super.visitInsn(opcode);
                    }
                };
            }
        };

        reader.accept(visitor, 0);
        if (!foundDraw[0]) {
            throw new IllegalArgumentException("Target animator draw method not found: " + DRAW_DESCRIPTOR);
        }
        return foundCall[0] ? writer.toByteArray() : classBytes;
    }
}
