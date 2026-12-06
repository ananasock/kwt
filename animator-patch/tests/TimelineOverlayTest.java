import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.lang.reflect.Method;

public class TimelineOverlayTest {
    public static void main(String[] args) throws Exception {
        Class<?> overlay = Class.forName(
                "mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator.TimelineOverlay");
        Class<?> timeline = Class.forName(
                "mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.GuiRecordTimeline");
        Class<?> context = Class.forName("mchorse.mclib.client.gui.framework.elements.utils.GuiContext");
        Method draw = overlay.getMethod("draw", timeline, context);
        if (!java.lang.reflect.Modifier.isStatic(draw.getModifiers())) {
            throw new AssertionError("Timeline hook must be static for ASM injection");
        }

        for (String locale : new String[] {"en_US", "ru_RU"}) {
            String resource = "assets/blockbuster/lang/" + locale + ".lang";
            InputStream input = overlay.getClassLoader().getResourceAsStream(resource);
            if (input == null) {
                throw new AssertionError("Missing localized timeline labels: " + resource);
            }
            String text = read(input);
            for (String key : new String[] {
                    "blockbuster.timeline.animator.readout",
                    "blockbuster.timeline.animator.help",
                    "blockbuster.timeline.animator.help_compact"}) {
                if (!text.contains(key + "=")) {
                    throw new AssertionError("Missing " + key + " in " + locale);
                }
            }
            if (!text.contains("Ctrl+Shift+L") || !text.contains("Ctrl+Z") || !text.contains("Ctrl+Y")) {
                throw new AssertionError("Missing Animator shortcuts in " + locale);
            }
            if (text.matches("(?s).*animator\\.help[^=]*=.*\\bK\\b.*")) {
                throw new AssertionError("Obsolete ambiguous K shortcut in " + locale);
            }
        }
    }

    private static String read(InputStream input) throws Exception {
        try (InputStream stream = input; ByteArrayOutputStream output = new ByteArrayOutputStream()) {
            byte[] buffer = new byte[4096];
            int read;
            while ((read = stream.read(buffer)) >= 0) {
                output.write(buffer, 0, read);
            }
            return new String(output.toByteArray(), "UTF-8");
        }
    }
}
