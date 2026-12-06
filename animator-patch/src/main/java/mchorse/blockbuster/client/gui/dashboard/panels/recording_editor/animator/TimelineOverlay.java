package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

import java.util.List;
import java.util.Locale;
import mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.GuiRecordTimeline;
import mchorse.blockbuster.recording.actions.Action;
import mchorse.blockbuster.recording.actions.MorphAction;
import mchorse.blockbuster.recording.data.Record;
import mchorse.mclib.client.gui.framework.elements.utils.GuiContext;
import mchorse.mclib.client.gui.utils.ScrollArea;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.FontRenderer;
import net.minecraft.client.gui.Gui;
import net.minecraft.client.resources.I18n;

/** Paint-only Animator timeline context. Deliberately does not participate in input. */
public final class TimelineOverlay {
    private static final String READOUT = "blockbuster.timeline.animator.readout";
    private static final String HELP = "blockbuster.timeline.animator.help";
    private static final String HELP_COMPACT = "blockbuster.timeline.animator.help_compact";
    private static final int KEY_COLOR = 0xFFFFCB54;
    private static final int TRANSITION_COLOR = 0xC34BC5E8;
    private static final int PLAYHEAD_COLOR = 0xFFFF647C;
    private static final int LABEL_BACKGROUND = 0xD0101720;
    private static final int TICKS_PER_SECOND = 20;
    private static final int MAX_TRANSITION_LOOKBACK_TICKS = 200;

    private TimelineOverlay() {
    }

    public static void draw(GuiRecordTimeline timeline, GuiContext context) {
        if (timeline == null || timeline.panel == null || timeline.panel.animator == null
                || !timeline.panel.animator.isVisible()) {
            return;
        }

        Record record = timeline.panel.record;
        if (record == null || record.actions == null || record.actions.isEmpty()) {
            return;
        }

        ScrollArea viewport = timeline.scroll;
        int tickWidth = viewport.scrollItemSize;
        if (tickWidth <= 0 || viewport.ex() <= viewport.x || viewport.ey() <= viewport.y) {
            return;
        }

        int frameCount = record.actions.size();
        int cursor = Math.max(0, Math.min(timeline.getCurrentTick(), frameCount - 1));
        int origin = viewport.x - viewport.scroll;
        int bandY = viewport.y + 1;
        int bandBottom = Math.min(viewport.ey(), bandY + 7);

        int firstTick = TimelineMetrics.firstVisibleTick(viewport.scroll, tickWidth, frameCount);
        int endTick = TimelineMetrics.visibleTickEnd(viewport.scroll, viewport.w, tickWidth, frameCount);
        firstTick = TimelineMetrics.markerScanStart(firstTick, MAX_TRANSITION_LOOKBACK_TICKS);
        drawPoseMarkers(record, viewport, origin, tickWidth, firstTick, endTick, bandY, bandBottom);
        drawPlayhead(viewport, origin, tickWidth, cursor);
        drawFooter(record, viewport, origin, tickWidth, cursor, frameCount);
    }

    private static void drawPoseMarkers(Record record, ScrollArea viewport, int origin, int tickWidth,
            int firstTick, int endTick, int bandY, int bandBottom) {
        for (int tick = firstTick; tick < endTick; tick++) {
            List<Action> actions = record.actions.get(tick);
            if (actions == null) {
                continue;
            }

            int keyX = TimelineMetrics.tickStartX(origin, tickWidth, tick);
            for (Action action : actions) {
                if (!(action instanceof MorphAction)) {
                    continue;
                }

                MorphAction morphAction = (MorphAction) action;
                if (morphAction.morph == null || !Posers.canPose(morphAction.morph)) {
                    continue;
                }

                int duration = Math.max(0, PoseKeyframes.duration(morphAction));
                int arrival = TimelineMetrics.arrivalTick(tick, duration, record.actions.size());
                if (duration > 0) {
                    long rawEndX = (long) origin + (long) tickWidth * ((long) tick + duration);
                    int endX = (int) Math.max(Integer.MIN_VALUE, Math.min(Integer.MAX_VALUE, rawEndX));
                    int left = Math.max(viewport.x, keyX + 1);
                    int right = Math.min(viewport.ex(), endX);
                    int transitionY = Math.min(viewport.ey(), bandY + 4);
                    int transitionBottom = Math.min(bandBottom, bandY + 7);
                    if (right > left && transitionBottom > transitionY) {
                        Gui.func_73734_a(left, transitionY, right, transitionBottom,
                                TRANSITION_COLOR);
                    }
                }

                if (arrival >= 0) {
                    int arrivalX = TimelineMetrics.tickStartX(origin, tickWidth, arrival);
                    if (arrivalX >= viewport.x && arrivalX < viewport.ex()) {
                        int keyBottom = Math.min(viewport.ey(), bandY + 5);
                        if (keyBottom > bandY) {
                            Gui.func_73734_a(arrivalX + 1, bandY, Math.min(viewport.ex(), arrivalX + 4),
                                keyBottom, KEY_COLOR);
                        }
                    }
                }
            }
        }
    }

    private static void drawPlayhead(ScrollArea viewport, int origin, int tickWidth, int cursor) {
        int x = TimelineMetrics.tickStartX(origin, tickWidth, cursor);
        if (x >= viewport.x && x < viewport.ex()) {
            Gui.func_73734_a(x, viewport.y, Math.min(viewport.ex(), x + 2), viewport.ey(), PLAYHEAD_COLOR);
        }
    }

    private static void drawFooter(Record record, ScrollArea viewport, int origin, int tickWidth,
            int cursor, int frameCount) {
        FontRenderer font = Minecraft.func_71410_x().field_71466_p;
        int fontHeight = Math.max(8, font.field_78288_b);
        if (viewport.ey() - viewport.y < fontHeight + 3) {
            return;
        }
        int y = viewport.ey() - fontHeight - 3;
        String seconds = String.format(Locale.ROOT, "%.2f", TimelineMetrics.secondsAtTick(cursor));
        String readout = I18n.func_135052_a(READOUT, new Object[] {cursor, seconds, frameCount});
        String help = I18n.func_135052_a(HELP, new Object[0]);
        String compactHelp = I18n.func_135052_a(HELP_COMPACT, new Object[0]);
        int left = viewport.x + 2;
        int filenameWidth = font.func_78256_a(record.filename) + 8;
        int right = viewport.ex() - 2 - filenameWidth;
        int available = right - left;
        if (available < 38) {
            return;
        }
        int playheadX = TimelineMetrics.tickStartX(origin, tickWidth, cursor) + tickWidth / 2;

        if (viewport.ey() - viewport.y >= fontHeight * 2 + 6) {
            String stackedHelp = font.func_78256_a(help) + 6 <= available ? help : compactHelp;
            int helpY = viewport.ey() - fontHeight - 3;
            int readoutY = helpY - fontHeight - 3;
            drawLabel(font, readout, left, readoutY, right);
            drawLabel(font, stackedHelp, left, helpY, right);
            return;
        }

        int readoutWidth = Math.min(available, font.func_78256_a(readout) + 6);
        int readoutX = Math.max(left, Math.min(playheadX + 4, right - readoutWidth));
        String shownHelp = help;
        int helpWidth = font.func_78256_a(shownHelp) + 6;
        if (helpWidth > available) {
            shownHelp = compactHelp;
            helpWidth = font.func_78256_a(shownHelp) + 6;
        }
        if (helpWidth > available) {
            shownHelp = fit(font, compactHelp, available - 6);
            helpWidth = font.func_78256_a(shownHelp) + 6;
        }

        int helpX = playheadX > (left + right) / 2 ? left : right - helpWidth;
        if (overlaps(helpX, helpX + helpWidth, readoutX, readoutX + readoutWidth)) {
            int opposite = helpX == left ? right - helpWidth : left;
            if (!overlaps(opposite, opposite + helpWidth, readoutX, readoutX + readoutWidth)) {
                helpX = opposite;
            } else {
                shownHelp = fit(font, compactHelp, Math.max(0, readoutX - left - 8));
                helpWidth = font.func_78256_a(shownHelp) + 6;
                helpX = left;
            }
        }

        drawLabel(font, readout, readoutX, y, right);
        if (helpWidth >= 38 && !shownHelp.isEmpty()) {
            drawLabel(font, shownHelp, helpX, y, right);
        }
    }

    private static void drawLabel(FontRenderer font, String text, int x, int y, int right) {
        String fitted = fit(font, text, Math.max(0, right - x - 6));
        if (fitted.isEmpty()) {
            return;
        }
        int width = font.func_78256_a(fitted) + 6;
        Gui.func_73734_a(x, y - 1, Math.min(right, x + width), y + font.field_78288_b + 2,
                LABEL_BACKGROUND);
        font.func_175063_a(fitted, (float) (x + 3), (float) y, 0xFFFFFF);
    }

    private static String fit(FontRenderer font, String text, int maxWidth) {
        if (maxWidth <= 0 || text == null || text.isEmpty()) {
            return "";
        }
        if (font.func_78256_a(text) <= maxWidth) {
            return text;
        }

        String suffix = "...";
        int suffixWidth = font.func_78256_a(suffix);
        int end = text.length();
        while (end > 0 && font.func_78256_a(text.substring(0, end)) + suffixWidth > maxWidth) {
            end--;
        }
        return end == 0 ? "" : text.substring(0, end) + suffix;
    }

    private static boolean overlaps(int leftA, int rightA, int leftB, int rightB) {
        return leftA < rightB && leftB < rightA;
    }
}
