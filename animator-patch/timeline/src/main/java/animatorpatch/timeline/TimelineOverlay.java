package animatorpatch.timeline;

import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.lang.reflect.Modifier;
import java.util.SortedSet;

/** Reflective bridge keeps the injected helper independent of Blockbuster's game dependencies. */
public final class TimelineOverlay {
    private static final int PANEL = 0xD9161D27;
    private static final int TRACK = 0xFF687484;
    private static final int KEY = 0xFFFFC857;
    private static final int ACTIVE_KEY = 0xFF56D9E8;
    private static final int PLAYHEAD = 0xFFFF626C;
    private static final int TEXT = 0xFFE8EDF5;
    private static final int MUTED = 0xFF9AA7B7;
    private static boolean reportedFailure;

    private TimelineOverlay() {
    }

    public static void draw(Object panel) {
        try {
            Object record = field(panel, "record");
            if (record == null) {
                return;
            }

            Object minecraft = minecraft(panel.getClass().getClassLoader());
            Object screen = fieldAny(minecraft, "currentScreen", "field_71462_r");
            if (screen == null) {
                return;
            }
            int screenWidth = integerField(screen, "width", "field_146294_l");
            int screenHeight = integerField(screen, "height", "field_146295_m");
            if (screenWidth < 160 || screenHeight < 100) {
                return;
            }

            int length = Math.max(1, ((Number) invoke(record, "getFullLength")).intValue());
            int tick = Math.max(0, Math.min(length, ((Number) field(panel, "tick")).intValue()));
            String limb = String.valueOf(field(panel, "limb"));
            boolean playing = Boolean.TRUE.equals(field(panel, "playing"));
            int selectedKey = selectedKeyTick(field(panel, "key"));
            SortedSet<Integer> keyTicks = keyTicks(panel.getClass().getClassLoader(), record);

            Class<?> gui = Class.forName("net.minecraft.client.gui.Gui", true, panel.getClass().getClassLoader());
            Method rectangle = rectangleMethod(gui);
            Object font = fieldAny(minecraft, "fontRendererObj", "field_71466_p");
            Method text = textMethod(font.getClass());

            int width = Math.min(390, screenWidth - 24);
            int left = (screenWidth - width) / 2;
            int top = screenHeight - 63;
            int right = left + width;
            fill(rectangle, left - 8, top - 22, right + 8, top + 24, PANEL);

            String title = "FRAME " + tick + " / " + length + "  |  "
                    + (limb == null || "null".equals(limb) || limb.length() == 0 ? "BODY" : limb)
                    + (playing ? "  |  PLAYING" : "  |  PAUSED");
            drawText(text, font, title, left, top - 17, TEXT);

            int barY = top;
            fill(rectangle, left, barY, right, barY + 4, TRACK);
            for (Integer markerTick : keyTicks) {
                if (markerTick == null) {
                    continue;
                }
                int x = positionForTick(markerTick, length, left, width);
                boolean selected = markerTick.intValue() == selectedKey;
                int color = selected ? ACTIVE_KEY : KEY;
                fill(rectangle, x - 1, barY - (selected ? 8 : 5), x + 2, barY + (selected ? 12 : 9), color);
                if (selected) {
                    fill(rectangle, x - 3, barY - 8, x + 4, barY - 5, color);
                }
            }

            int playhead = positionForTick(tick, length, left, width);
            fill(rectangle, playhead - 1, barY - 10, playhead + 2, barY + 13, PLAYHEAD);
            drawText(text, font, "0", left, barY + 8, MUTED);
            String end = Integer.toString(length);
            drawText(text, font, end, right - end.length() * 6, barY + 8, MUTED);
        } catch (Throwable error) {
            if (!reportedFailure) {
                reportedFailure = true;
                System.err.println("Blockbuster animator timeline overlay unavailable: " + error.getClass().getSimpleName());
            }
        }
    }

    static int positionForTick(int tick, int length, int left, int width) {
        if (width <= 1 || length <= 0) {
            return left;
        }
        int bounded = Math.max(0, Math.min(length, tick));
        return left + Math.round((float) bounded / (float) length * (width - 1));
    }

    private static Object minecraft(ClassLoader loader) throws Exception {
        Class<?> type = Class.forName("net.minecraft.client.Minecraft", true, loader);
        Method getter = methodAny(type, new String[] {"getMinecraft", "func_71410_x"}, 0);
        return getter.invoke(null);
    }

    private static SortedSet<Integer> keyTicks(ClassLoader loader, Object record) throws Exception {
        Class<?> type = Class.forName("mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator.PoseKeyframes", true, loader);
        for (Method method : type.getDeclaredMethods()) {
            if ("keyTicks".equals(method.getName()) && method.getParameterTypes().length == 1) {
                method.setAccessible(true);
                @SuppressWarnings("unchecked")
                SortedSet<Integer> ticks = (SortedSet<Integer>) method.invoke(null, record);
                return ticks;
            }
        }
        throw new NoSuchMethodException("PoseKeyframes.keyTicks");
    }

    private static int selectedKeyTick(Object key) {
        if (key == null) {
            return Integer.MIN_VALUE;
        }
        try {
            return ((Number) field(key, "tick")).intValue();
        } catch (Exception ignored) {
            return Integer.MIN_VALUE;
        }
    }

    private static Method rectangleMethod(Class<?> gui) throws Exception {
        return methodAny(gui, new String[] {"drawRect", "func_73734_a"}, 5);
    }

    private static Method textMethod(Class<?> font) throws Exception {
        String[] names = {"drawString", "func_78276_b", "func_175063_a", "func_175065_a"};
        for (Method method : font.getMethods()) {
            Class<?>[] params = method.getParameterTypes();
            if (contains(names, method.getName()) && (params.length == 4 || params.length == 5)
                    && params[0] == String.class && isNumber(params[1]) && isNumber(params[2])
                    && (params[3] == int.class || params[3] == Integer.class)
                    && (params.length == 4 || params[4] == boolean.class || params[4] == Boolean.class)) {
                return method;
            }
        }
        throw new NoSuchMethodException("FontRenderer.drawString");
    }

    private static Method methodAny(Class<?> type, String[] names, int parameterCount) throws Exception {
        for (Method method : type.getMethods()) {
            if (contains(names, method.getName()) && method.getParameterTypes().length == parameterCount) {
                method.setAccessible(true);
                return method;
            }
        }
        for (Method method : type.getDeclaredMethods()) {
            if (contains(names, method.getName()) && method.getParameterTypes().length == parameterCount) {
                method.setAccessible(true);
                return method;
            }
        }
        throw new NoSuchMethodException(type.getName());
    }

    private static Object fieldAny(Object owner, String... names) throws Exception {
        for (String name : names) {
            try {
                return field(owner, name);
            } catch (NoSuchFieldException ignored) {
                // Try the mapped name for this runtime.
            }
        }
        throw new NoSuchFieldException(names[0]);
    }

    private static int integerField(Object owner, String... names) throws Exception {
        return ((Number) fieldAny(owner, names)).intValue();
    }

    private static Object field(Object owner, String name) throws Exception {
        for (Class<?> type = owner.getClass(); type != null; type = type.getSuperclass()) {
            try {
                Field field = type.getDeclaredField(name);
                field.setAccessible(true);
                return field.get(owner);
            } catch (NoSuchFieldException ignored) {
                // Search inherited fields as well.
            }
        }
        throw new NoSuchFieldException(owner.getClass().getName() + "." + name);
    }

    private static Object invoke(Object owner, String name) throws Exception {
        Method method = owner.getClass().getMethod(name);
        return method.invoke(owner);
    }

    private static void fill(Method method, int left, int top, int right, int bottom, int color) throws Exception {
        method.invoke(null, left, top, right, bottom, color);
    }

    private static void drawText(Method method, Object font, String value, int x, int y, int color) throws Exception {
        Class<?>[] params = method.getParameterTypes();
        Object px = params[1] == float.class || params[1] == Float.class ? (float) x : x;
        Object py = params[2] == float.class || params[2] == Float.class ? (float) y : y;
        if (params.length == 5) {
            method.invoke(font, value, px, py, color, false);
        } else {
            method.invoke(font, value, px, py, color);
        }
    }

    private static boolean contains(String[] names, String value) {
        for (String name : names) {
            if (name.equals(value)) {
                return true;
            }
        }
        return false;
    }

    private static boolean isNumber(Class<?> type) {
        return type == int.class || type == Integer.class || type == float.class || type == Float.class;
    }
}
