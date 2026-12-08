package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.WeakHashMap;
import mchorse.mclib.client.gui.framework.GuiBase;
import mchorse.mclib.client.gui.framework.elements.GuiElement;
import mchorse.mclib.client.gui.framework.elements.utils.GuiContext;
import mchorse.mclib.client.gui.utils.keys.IKey;
import mchorse.mclib.utils.Interpolation;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.FontRenderer;
import net.minecraft.client.gui.Gui;
import net.minecraft.client.resources.I18n;
import org.lwjgl.input.Keyboard;
import org.lwjgl.input.Mouse;

/** Visual easing chooser for the selected pose key. Every cell animates its own curve. */
public final class InterpolationPicker extends GuiElement {
    private static final Map<GuiAnimatorPanel, InterpolationPicker> PICKERS = new WeakHashMap<GuiAnimatorPanel, InterpolationPicker>();
    private static final String[] FAMILIES = {"linear", "quad", "cubic", "exp", "back", "elastic",
            "bounce", "sine", "quart", "quint", "circle"};
    private static final int PAD = 8, HEADER = 14, FOOTER = 54, GAP = 6, SAMPLES = 64;
    private static final int DIM = 0x70000000, BG = 0xF2141A24, EDGE = 0xFF44525F, CELL = 0xFF1E2632,
            HOVER = 0xFF2E3C4E, PICKED = 0xFF2A5C96, GRID = 0xFF35404E, CURVE = 0xFFEAF0F4,
            DOT = 0xFF64E4C6, TEXT = 0xFFEAF0F4, MUTED = 0xFFA6B6C5;
    private static final long PERIOD = 1700L;

    private final GuiAnimatorPanel panel;
    private boolean open, down;
    private Object opened;
    private Interpolation hover;

    private static final class Cell {
        final int x, y, w, h;
        final Interpolation type;

        Cell(int x, int y, int w, int h, Interpolation type) {
            this.x = x; this.y = y; this.w = w; this.h = h; this.type = type;
        }

        boolean inside(int mx, int my) { return mx >= x && mx < x + w && my >= y && my < y + h; }
    }

    private static final class Layout {
        int x, y, w, h, nameW, cellW, cellH, footerY;
        final List<Cell> cells = new ArrayList<Cell>();
    }

    private InterpolationPicker(Minecraft mc, GuiAnimatorPanel panel) {
        super(mc);
        this.panel = panel;
        setVisible(false);
    }

    public static void install(GuiAnimatorPanel panel, Minecraft mc) {
        InterpolationPicker picker = new InterpolationPicker(mc, panel);
        picker.flex().relative(panel).w(1F).h(1F);
        panel.add(picker);
        panel.interpolation.callback = b -> picker.toggle();
        panel.interpolations.setVisible(false);
        PICKERS.put(panel, picker);
    }

    /** Called once per frame after the Animator has drawn: label sync plus the popup on top. */
    public static void frame(GuiAnimatorPanel panel) {
        PoseKeyframes.Key key = panel.key;
        if (key != null && key.animation() != null) {
            String name = name(key.animation().interp);
            FontRenderer font = Minecraft.func_71410_x().field_71466_p;
            int room = Math.max(20, panel.interpolation.area.w - 10);
            if (font.func_78256_a(name) > room) name = font.func_78269_a(name, room - font.func_78256_a("...")) + "...";
            if (!name.equals(panel.interpolation.label.get())) panel.interpolation.label = IKey.str(name);
        }
        InterpolationPicker picker = PICKERS.get(panel);
        if (picker != null) picker.drawPopup();
    }

    private void toggle() {
        PoseKeyframes.Key key = panel.key;
        if (open || key == null || panel.isPlaying()) { close(); return; }
        open = true;
        opened = key.action;
        down = Mouse.isButtonDown(0) || Mouse.isButtonDown(1); // ignore the press that opened it
        setVisible(true);
    }

    private void close() { open = false; opened = null; hover = null; setVisible(false); }

    private boolean stale() {
        PoseKeyframes.Key key = panel.key;
        return key == null || key.action != opened || panel.isPlaying() || !panel.isVisible();
    }

    private static String name(Interpolation type) {
        if (type == null) return "";
        String name = type.getName();
        return name == null || name.equals(type.getKey()) ? type.name() : name;
    }

    private static String lang(String key) { return I18n.func_135052_a("blockbuster.animator.interp." + key); }

    private static Interpolation of(String family, String edge) {
        return family.equals("linear") ? Interpolation.LINEAR
                : Interpolation.valueOf(family.toUpperCase(Locale.ROOT) + "_" + edge);
    }

    private Layout layout() {
        Layout l = new Layout();
        int availW = area.w - 2 * PAD - GAP, availH = area.h - 2 * PAD - HEADER - FOOTER;
        l.nameW = availW >= 2 * 68 + 6 * 40 ? 68 : 40;
        l.cellW = Math.max(26, (availW - 2 * l.nameW) / 6);
        l.cellH = Math.max(14, Math.min(30, availH / 6));
        l.w = 2 * (l.nameW + 3 * l.cellW) + GAP + 2 * PAD;
        l.h = 2 * PAD + HEADER + 6 * l.cellH + FOOTER;
        l.x = area.x + (area.w - l.w) / 2;
        l.y = area.y + Math.max(2, (area.h - l.h) / 2);
        l.footerY = l.y + PAD + HEADER + 6 * l.cellH;
        String[] edges = {"IN", "OUT", "INOUT"};
        for (int i = 0; i < FAMILIES.length; i++) {
            int block = i < 6 ? 0 : 1, row = i < 6 ? i : i - 6;
            int bx = l.x + PAD + block * (l.nameW + 3 * l.cellW + GAP) + l.nameW;
            int by = l.y + PAD + HEADER + row * l.cellH;
            if (i == 0) {
                l.cells.add(new Cell(bx, by, 3 * l.cellW, l.cellH, Interpolation.LINEAR));
                continue;
            }
            for (int j = 0; j < 3; j++) {
                l.cells.add(new Cell(bx + j * l.cellW, by, l.cellW, l.cellH, of(FAMILIES[i], edges[j])));
            }
        }
        return l;
    }

    @Override
    public boolean mouseClicked(GuiContext c) {
        if (!open) return false;
        if (stale()) { close(); return false; }
        Layout l = layout();
        if (c.mouseButton == 0) {
            for (Cell cell : l.cells) {
                if (cell.inside(c.mouseX, c.mouseY)) { apply(cell.type); close(); return true; }
            }
        }
        boolean inside = c.mouseX >= l.x && c.mouseX < l.x + l.w && c.mouseY >= l.y && c.mouseY < l.y + l.h;
        if (!inside) close();
        return true;
    }

    @Override
    public boolean mouseScrolled(GuiContext c) { return open; }

    @Override
    public boolean keyTyped(GuiContext c) {
        if (open && c.keyCode == Keyboard.KEY_ESCAPE) { close(); return true; }
        return false;
    }

    private void apply(Interpolation type) {
        PoseKeyframes.Key key = panel.key;
        if (key == null || key.animation() == null || key.animation().interp == type) return;
        UndoHistory.beginBatch(panel);
        try {
            key.animation().interp = type;
            panel.onPoseChanged();
            panel.flush();
        } finally { UndoHistory.endBatch(panel); }
    }

    private void drawPopup() {
        if (!open) return;
        if (stale()) { close(); return; }
        GuiContext c = GuiBase.getCurrent();
        if (c == null) return;
        FontRenderer font = Minecraft.func_71410_x().field_71466_p;
        Layout l = layout();
        // Presses outside the Animator never reach this element, so watch the mouse directly.
        boolean pressed = Mouse.isButtonDown(0) || Mouse.isButtonDown(1);
        boolean fresh = pressed && !down;
        down = pressed;
        if (fresh && !(c.mouseX >= l.x && c.mouseX < l.x + l.w && c.mouseY >= l.y && c.mouseY < l.y + l.h)) {
            close();
            return;
        }
        Interpolation picked = panel.key.animation().interp;
        hover = null;
        for (Cell cell : l.cells) if (cell.inside(c.mouseX, c.mouseY)) hover = cell.type;
        Interpolation shown = hover != null ? hover : picked;
        double t = phase();

        rect(area.x, area.y, area.ex(), area.ey(), DIM);
        rect(l.x - 1, l.y - 1, l.x + l.w + 1, l.y + l.h + 1, EDGE);
        rect(l.x, l.y, l.x + l.w, l.y + l.h, BG);

        String[] heads = {lang("in"), lang("out"), lang("inout")};
        for (int block = 0; block < 2; block++) {
            int bx = l.x + PAD + block * (l.nameW + 3 * l.cellW + GAP) + l.nameW;
            for (int j = 0; j < 3; j++) {
                String h = trim(font, heads[j], l.cellW - 2);
                font.func_175063_a(h, bx + j * l.cellW + (l.cellW - font.func_78256_a(h)) / 2, l.y + PAD + 3, MUTED);
            }
        }
        for (int i = 0; i < FAMILIES.length; i++) {
            int block = i < 6 ? 0 : 1, row = i < 6 ? i : i - 6;
            int nx = l.x + PAD + block * (l.nameW + 3 * l.cellW + GAP);
            String label = trim(font, I18n.func_135052_a("mclib.interpolations." + FAMILIES[i]), l.nameW - 4);
            font.func_175063_a(label, nx, l.y + PAD + HEADER + row * l.cellH + (l.cellH - 8) / 2, MUTED);
        }
        for (Cell cell : l.cells) {
            boolean isPicked = cell.type == picked, isHover = cell.type == hover;
            rect(cell.x + 1, cell.y + 1, cell.x + cell.w - 1, cell.y + cell.h - 1,
                    isPicked ? PICKED : isHover ? HOVER : CELL);
            if (isPicked || isHover) {
                outline(cell.x + 1, cell.y + 1, cell.x + cell.w - 1, cell.y + cell.h - 1, isPicked ? CURVE : DOT);
            }
            plot(cell.type, cell.x + 5, cell.y + 4, cell.w - 10, cell.h - 8, t, false);
        }

        int fy = l.footerY + 4, fh = FOOTER - 8, curveW = Math.min(84, l.w / 3);
        rect(l.x + PAD, fy, l.x + l.w - PAD, fy + fh, CELL);
        plot(shown, l.x + PAD + 6, fy + 6, curveW, fh - 12, t, true);
        int tx = l.x + PAD + curveW + 20, right = l.x + l.w - PAD - 8;
        font.func_175063_a(trim(font, name(shown), right - tx), tx, fy + 7, TEXT);
        double[] range = range(shown);
        int railY = fy + fh - 15, railW = Math.max(10, right - tx - 6);
        rect(tx, railY, tx + railW + 6, railY + 1, GRID);
        rect(tx, railY - 3, tx + 1, railY + 4, GRID);
        rect(tx + railW + 5, railY - 3, tx + railW + 6, railY + 4, GRID);
        double f = shown.interpolate(0F, 1F, (float) t);
        int bx = tx + (int) Math.round((f - range[0]) / (range[1] - range[0]) * railW);
        rect(bx - 3, railY - 3, bx + 4, railY + 4, DOT);
    }

    private static double phase() {
        double p = (System.currentTimeMillis() % PERIOD) / (double) PERIOD;
        return Math.max(0, Math.min(1, (p - 0.12) / 0.7));
    }

    private static double[] range(Interpolation type) {
        double lo = 0, hi = 1;
        for (int i = 0; i <= SAMPLES; i++) {
            double v = type.interpolate(0F, 1F, i / (float) SAMPLES);
            lo = Math.min(lo, v);
            hi = Math.max(hi, v);
        }
        return new double[]{lo, hi};
    }

    private void plot(Interpolation type, int x, int y, int w, int h, double t, boolean big) {
        if (w < 4 || h < 4) return;
        double[] r = range(type);
        int zero = mapY(0, r, y, h), one = mapY(1, r, y, h);
        rect(x, zero, x + w, zero + 1, GRID);
        rect(x, one, x + w, one + 1, GRID);
        int previous = mapY(type.interpolate(0F, 1F, 0F), r, y, h);
        for (int i = 1; i <= w; i++) {
            int py = mapY(type.interpolate(0F, 1F, i / (float) w), r, y, h);
            rect(x + i - 1, Math.min(previous, py), x + i, Math.max(previous, py) + 1, CURVE);
            previous = py;
        }
        int dx = x + (int) Math.round(t * w), dy = mapY(type.interpolate(0F, 1F, (float) t), r, y, h);
        int s = big ? 3 : 2;
        rect(dx - s, dy - s, dx + s + 1, dy + s + 1, DOT);
    }

    private static int mapY(double value, double[] range, int y, int h) {
        return y + h - (int) Math.round((value - range[0]) / (range[1] - range[0]) * h);
    }

    private static String trim(FontRenderer font, String text, int width) {
        if (width <= 0) return "";
        return font.func_78256_a(text) <= width ? text : font.func_78269_a(text, width);
    }

    private static void outline(int x1, int y1, int x2, int y2, int color) {
        rect(x1, y1, x2, y1 + 1, color);
        rect(x1, y2 - 1, x2, y2, color);
        rect(x1, y1, x1 + 1, y2, color);
        rect(x2 - 1, y1, x2, y2, color);
    }

    private static void rect(int x1, int y1, int x2, int y2, int color) {
        if (x2 > x1 && y2 > y1) Gui.func_73734_a(x1, y1, x2, y2, color);
    }
}
