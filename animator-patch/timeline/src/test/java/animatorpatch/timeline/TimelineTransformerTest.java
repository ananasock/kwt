package animatorpatch.timeline;

import org.junit.Test;
import org.objectweb.asm.ClassReader;
import org.objectweb.asm.ClassWriter;
import org.objectweb.asm.MethodVisitor;
import org.objectweb.asm.Opcodes;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertSame;
import static org.junit.Assert.assertTrue;

public class TimelineTransformerTest implements Opcodes {
    @Test
    public void addsOverlayAtAnimatorDrawReturnAndIsIdempotent() {
        byte[] original = animatorClass();
        byte[] transformed = TimelineTransformer.transform(TimelineTransformer.TARGET, original);
        assertEquals(1, overlayCalls(transformed));
        assertEquals(1, overlayCalls(TimelineTransformer.transform(TimelineTransformer.TARGET, transformed)));
    }

    @Test
    public void leavesOtherClassesUntouched() {
        byte[] original = animatorClass();
        assertSame(original, TimelineTransformer.transform("unrelated/Gui", original));
    }

    @Test
    public void mapsTicksAcrossTrackAndClampsToEnds() {
        assertEquals(10, TimelineOverlay.positionForTick(0, 100, 10, 91));
        assertEquals(55, TimelineOverlay.positionForTick(50, 100, 10, 91));
        assertEquals(100, TimelineOverlay.positionForTick(100, 100, 10, 91));
        assertEquals(10, TimelineOverlay.positionForTick(-4, 100, 10, 91));
        assertEquals(100, TimelineOverlay.positionForTick(120, 100, 10, 91));
        assertEquals(10, TimelineOverlay.positionForTick(40, 0, 10, 91));
    }

    private static byte[] animatorClass() {
        ClassWriter writer = new ClassWriter(ClassWriter.COMPUTE_MAXS);
        writer.visit(V1_8, ACC_PUBLIC, TimelineTransformer.TARGET, null, "java/lang/Object", null);
        MethodVisitor constructor = writer.visitMethod(ACC_PUBLIC, "<init>", "()V", null, null);
        constructor.visitCode();
        constructor.visitVarInsn(ALOAD, 0);
        constructor.visitMethodInsn(INVOKESPECIAL, "java/lang/Object", "<init>", "()V", false);
        constructor.visitInsn(RETURN);
        constructor.visitMaxs(0, 0);
        constructor.visitEnd();
        MethodVisitor draw = writer.visitMethod(ACC_PUBLIC, "draw", TimelineTransformer.DRAW_DESCRIPTOR, null, null);
        draw.visitCode();
        draw.visitInsn(RETURN);
        draw.visitMaxs(0, 0);
        draw.visitEnd();
        writer.visitEnd();
        return writer.toByteArray();
    }

    private static int overlayCalls(byte[] classBytes) {
        final int[] calls = {0};
        new ClassReader(classBytes).accept(new org.objectweb.asm.ClassVisitor(ASM5) {
            @Override
            public MethodVisitor visitMethod(int access, String name, String descriptor, String signature, String[] exceptions) {
                return new MethodVisitor(ASM5) {
                    @Override
                    public void visitMethodInsn(int opcode, String owner, String methodName, String methodDescriptor, boolean isInterface) {
                        if (opcode == INVOKESTATIC && "animatorpatch/timeline/TimelineOverlay".equals(owner)
                                && "draw".equals(methodName)) {
                            calls[0]++;
                        }
                    }
                };
            }
        }, 0);
        return calls[0];
    }
}
