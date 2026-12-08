package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

import java.util.List;
import java.util.Map;
import java.util.NavigableMap;
import mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.GuiRecordTimeline;
import mchorse.blockbuster.network.server.recording.actions.ServerHandlerActionsChange;
import mchorse.blockbuster.recording.actions.Action;
import mchorse.blockbuster.recording.actions.MorphAction;
import mchorse.blockbuster.recording.data.Record;
import net.minecraft.entity.EntityLivingBase;

/** Ctrl+click two points on the timeline: animate exactly from the first to the second. */
final class KeyLink {
    private KeyLink() {}

    /** A tick that is not already a key becomes a plain hold, with no blend inferred from the previous state. */
    private static PoseKeyframes.Key holdKey(GuiAnimatorPanel p, Record r, int tick, NavigableMap<Integer, Integer> blends) {
        PoseKeyframes.Key key = PoseKeyframes.findKey(r, tick);
        if (key != null) return key;
        EntityLivingBase actor = p.preview == null ? null : p.preview.entity();
        key = PoseKeyframes.ensureKey(r, p.getBaseMorph(), tick, actor);
        if (key == null) return null;
        Map.Entry<Integer, Integer> inside = blends.floorEntry(tick);
        boolean splitInBlend = inside != null && inside.getValue() > tick;
        if (!splitInBlend && key.tick != tick) PoseKeyframes.setTransition(r, key, tick, 0);
        return key;
    }

    private static boolean otherMorphs(Record r, int from, int to, PoseKeyframes.Key a, PoseKeyframes.Key b) {
        for (int t = Math.max(0, from); t <= to && t < r.actions.size(); t++) {
            List<Action> row = r.actions.get(t);
            if (row == null) continue;
            for (Action action : row) {
                if (action instanceof MorphAction && action != a.action && action != b.action) return true;
            }
        }
        return false;
    }

    /** @return the later tick on success, otherwise -1 and nothing is changed beyond keys that already existed. */
    static int link(GuiRecordTimeline t, Record r, int one, int two, NavigableMap<Integer, Integer> blends) {
        int from = Math.min(one, two), to = Math.max(one, two);
        GuiAnimatorPanel p = t.panel.animator;
        if (to - from < 1 || p.isPlaying()) return -1;
        p.flush();
        int result = -1;
        UndoHistory.beginBatch(p);
        try {
            PoseKeyframes.Key first = holdKey(p, r, from, blends);
            PoseKeyframes.Key second = first == null ? null : holdKey(p, r, to, blends);
            if (first != null && second != null) first = PoseKeyframes.findKey(r, from);
            if (first != null && second != null && first.action != second.action
                    && !otherMorphs(r, Math.min(second.tick, from), to, first, second)) {
                PoseKeyframes.setTransition(r, second, to, to - from);
                AnimatorSettings.applyDefault(second.animation());
                ServerHandlerActionsChange.editAction(second.action, r, second.tick, r.getActionIndex(second.tick, second.action));
                result = to;
            }
            p.onShow();
            t.refresh();
        } finally {
            UndoHistory.endBatch(p);
        }
        return result;
    }
}
