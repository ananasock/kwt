package animatorpatch.timeline;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.util.Locale;
import java.util.jar.JarEntry;
import java.util.jar.JarFile;
import java.util.jar.JarOutputStream;

public final class TimelineJarPatcher {
    private static final String TARGET_ENTRY = TimelineTransformer.TARGET + ".class";
    private static final String HELPER_ENTRY = "animatorpatch/timeline/TimelineOverlay.class";

    private TimelineJarPatcher() {
    }

    public static void main(String[] args) throws Exception {
        if (args.length != 2) {
            System.err.println("Usage: java -jar animator-timeline-patch.jar <blockbuster.jar> <patched.jar>");
            System.exit(2);
        }

        File input = new File(args[0]);
        File output = new File(args[1]);
        File parent = output.getAbsoluteFile().getParentFile();
        if (parent != null && !parent.isDirectory() && !parent.mkdirs()) {
            throw new IOException("Could not create output directory: " + parent);
        }

        File temporary = File.createTempFile("animator-timeline-", ".jar", parent);
        boolean replaced = false;
        try {
            patch(input, temporary);
            Files.move(temporary.toPath(), output.toPath(), StandardCopyOption.REPLACE_EXISTING);
            replaced = true;
        } finally {
            if (!replaced) {
                Files.deleteIfExists(temporary.toPath());
            }
        }
        System.out.println("Patched animator timeline: " + output.getAbsolutePath());
    }

    private static void patch(File input, File output) throws IOException {
        boolean foundTarget = false;
        boolean alreadyPatched = false;

        try (JarFile source = new JarFile(input);
             JarOutputStream target = new JarOutputStream(new FileOutputStream(output))) {
            byte[] buffer = new byte[16384];
            java.util.Enumeration<JarEntry> entries = source.entries();
            while (entries.hasMoreElements()) {
                JarEntry entry = entries.nextElement();
                String name = entry.getName();
                if (isSignature(name) || HELPER_ENTRY.equals(name)) {
                    continue;
                }

                JarEntry copy = new JarEntry(name);
                if (entry.getTime() >= 0) {
                    copy.setTime(entry.getTime());
                }
                target.putNextEntry(copy);
                if (!entry.isDirectory()) {
                    try (InputStream stream = source.getInputStream(entry)) {
                        if (TARGET_ENTRY.equals(name)) {
                            foundTarget = true;
                            byte[] original = readFully(stream);
                            byte[] transformed = TimelineTransformer.transform(TimelineTransformer.TARGET, original);
                            alreadyPatched = transformed == original;
                            target.write(transformed);
                        } else {
                            int count;
                            while ((count = stream.read(buffer)) != -1) {
                                target.write(buffer, 0, count);
                            }
                        }
                    }
                }
                target.closeEntry();
            }

            if (!foundTarget) {
                throw new IOException("Not a supported Blockbuster jar: animator panel class not found");
            }
            target.putNextEntry(new JarEntry(HELPER_ENTRY));
            try (InputStream helper = TimelineOverlay.class.getResourceAsStream("/" + HELPER_ENTRY)) {
                if (helper == null) {
                    throw new IOException("Timeline helper class is missing from the patcher jar");
                }
                int count;
                while ((count = helper.read(buffer)) != -1) {
                    target.write(buffer, 0, count);
                }
            }
            target.closeEntry();
        }

        System.out.println(alreadyPatched ? "Animator draw hook was already present." : "Installed animator draw hook.");
    }

    private static byte[] readFully(InputStream stream) throws IOException {
        java.io.ByteArrayOutputStream output = new java.io.ByteArrayOutputStream();
        byte[] buffer = new byte[16384];
        int count;
        while ((count = stream.read(buffer)) != -1) {
            output.write(buffer, 0, count);
        }
        return output.toByteArray();
    }

    private static boolean isSignature(String name) {
        String upper = name.toUpperCase(Locale.ROOT);
        if (!upper.startsWith("META-INF/")) {
            return false;
        }
        return upper.endsWith(".SF") || upper.endsWith(".RSA") || upper.endsWith(".DSA") || upper.endsWith(".EC");
    }
}
