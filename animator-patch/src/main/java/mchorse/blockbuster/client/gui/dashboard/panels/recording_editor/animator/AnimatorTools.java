package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

import mchorse.mclib.client.gui.framework.GuiBase;
import mchorse.mclib.client.gui.framework.elements.buttons.GuiIconElement;
import mchorse.mclib.client.gui.framework.elements.context.GuiSimpleContextMenu;
import mchorse.mclib.client.gui.framework.elements.utils.GuiContext;
import mchorse.mclib.client.gui.utils.Icons;
import mchorse.mclib.client.gui.utils.keys.IKey;
import mchorse.mclib.utils.Direction;
import net.minecraft.client.Minecraft;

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
            context.setContextMenu(menu);
        });
        more.tooltip(label("title"), Direction.BOTTOM);
        more.flex().relative(panel.tools).set(109, 0, 20, 20);
        panel.tools.add(more);
    }

    private AnimatorTools() {}
}
