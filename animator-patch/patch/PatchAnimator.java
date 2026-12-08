import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.ClassNode;

/** Offline, build-time edits; no transformer or ASM library is installed with the mod. */
public class PatchAnimator {
    private static byte[] bytes(ClassReader r, ClassNode n) {
        ClassWriter w = new ClassWriter(r, 0);
        n.accept(w);
        return w.toByteArray();
    }

    public static void main(String[] args) throws Exception {
        Set<String> changed = new TreeSet<>();
        try (ZipFile in = new ZipFile(args[0])) {
            for (ZipEntry e : Collections.list(in.entries())) {
                if (!e.getName().endsWith(".class")) continue;
                ClassReader r;
                try (InputStream stream = in.getInputStream(e)) { r = new ClassReader(stream); }
                ClassNode n = new ClassNode();
                r.accept(n, 0);
                byte[] before = bytes(r, n);
                UndoPatch.apply(n);
                LayerPatch.apply(n);
                TimelinePatch.apply(n);
                ToolsPatch.apply(n);
                PrecedencePatch.apply(n);
                SettingsPatch.apply(n);
                if (Arrays.equals(before, bytes(r, n))) continue;
                ClassWriter w = new ClassWriter(r, ClassWriter.COMPUTE_FRAMES);
                n.accept(w);
                Path path = Paths.get(args[1], e.getName());
                Files.createDirectories(path.getParent());
                Files.write(path, w.toByteArray());
                changed.add(n.name);
            }
        }
        if (changed.isEmpty()) throw new IllegalStateException("No Animator hooks installed");
        System.out.println("Updated " + String.join(", ", changed));
    }
}
