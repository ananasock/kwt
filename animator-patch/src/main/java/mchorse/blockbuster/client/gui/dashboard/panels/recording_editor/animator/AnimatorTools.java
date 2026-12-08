package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

import mchorse.mclib.client.gui.framework.GuiBase;
import mchorse.mclib.client.gui.framework.elements.buttons.GuiIconElement;
import mchorse.mclib.client.gui.framework.elements.context.GuiSimpleContextMenu;
import mchorse.mclib.client.gui.framework.elements.utils.GuiContext;
import mchorse.mclib.client.gui.utils.Icons;
import mchorse.mclib.client.gui.utils.keys.IKey;
import mchorse.mclib.client.gui.framework.elements.GuiElement;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.FontRenderer;
import net.minecraft.client.gui.Gui;
import java.util.List;

public final class AnimatorTools {
    private static IKey label(String key) {
        return IKey.lang("blockbuster.animator.tools." + key);
    }

    public static void install(GuiAnimatorPanel panel, Minecraft mc) {
        GuiIconElement more = new GuiIconElement(mc, Icons.MORE, b -> {
            GuiContext context = GuiBase.getCurrent();
            if (context == null) return;
            GuiSimpleContextMenu menu = new GuiSimpleContextMenu(mc).shadow();
            menu.action(Icons.MOVE_LEFT, label("undo"), () -> UndoHistory.undo(panel));
            menu.action(Icons.MOVE_RIGHT, label("redo"), () -> UndoHistory.redo(panel));
            int stage = LayerTools.stage(panel);
            menu.action(Icons.LIMB, label(stage == 0 ? "start" : stage == 1 ? "end" : "apply"),
                    () -> LayerTools.advance(panel));
            if (stage != 0) menu.action(Icons.CLOSE, label("cancel"), () -> LayerTools.cancel(panel));
            AttachmentTransfer.addToolsActions(panel,mc,menu);
            context.setContextMenu(menu);
        });
        more.flex().relative(panel.tools).set(109, 0, 20, 20);
        panel.tools.add(more);
        AttachmentTransfer.install(panel,mc);
        InterpolationPicker.install(panel,mc);
        for (GuiElement child : panel.getChildren(GuiElement.class)) { child.hideTooltip(); child.tooltip=null; }
    }

    public static int skipDuplicate(FontRenderer font, String value, float x, float y, int color) { return 0; }

    private static String notice;
    private static long deadline;
    static void error(String value) {
        notice = value;
        deadline = System.currentTimeMillis() + 5500;
    }
    public static void showNotice(GuiAnimatorPanel panel) {
        InterpolationPicker.frame(panel);
        if (notice == null || System.currentTimeMillis() >= deadline || !panel.tools.isVisible()) return;
        FontRenderer font = Minecraft.func_71410_x().field_71466_p;
        int left = panel.area.x + 8, right = panel.area.ex() - 8;
        int top = panel.area.y + 28;
        List<String> lines = font.func_78271_c(notice, Math.max(40, right - left - 12));
        Gui.func_73734_a(left, top, right, top + lines.size() * 10 + 6, 0xF018212B);
        for (String line : lines) {
            font.func_175063_a(line, left + 5, top + 3, 0xFFDFEFFF);
            top += 10;
        }
    }
    private AnimatorTools() {}
}
