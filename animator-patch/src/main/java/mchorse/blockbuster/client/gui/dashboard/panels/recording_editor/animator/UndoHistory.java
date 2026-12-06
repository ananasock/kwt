package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Deque;
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

import mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.GuiRecordingEditorPanel;
import mchorse.blockbuster.network.server.recording.actions.ServerHandlerActionsChange;
import mchorse.blockbuster.recording.actions.Action;
import mchorse.blockbuster.recording.actions.ActionRegistry;
import mchorse.blockbuster.recording.data.Record;
import mchorse.mclib.client.gui.framework.elements.input.GuiBaseTextElement;
import mchorse.mclib.client.gui.framework.elements.utils.GuiContext;
import net.minecraft.nbt.NBTTagCompound;
import org.lwjgl.input.Keyboard;

/** Runtime undo/redo history for the recording animator. */
public final class UndoHistory {
    private static final long GROUP_WINDOW_MS = 500L;
    private static final int MAX_HISTORY = 32;
    private static final Map<GuiAnimatorPanel, History> HISTORIES = new WeakHashMap<GuiAnimatorPanel, History>();

    private static final Field RECORD = field(GuiAnimatorPanel.class, "record");
    private static final Field KEY = field(GuiAnimatorPanel.class, "key");
    private static final Field LIMB = field(GuiAnimatorPanel.class, "limb");
    private static final Field TICK = field(GuiAnimatorPanel.class, "tick");
    private static final Field DIRTY = field(GuiAnimatorPanel.class, "dirty");
    private static final Field REBUILD = field(GuiAnimatorPanel.class, "rebuild");
    private static final Method UPDATE_EDITOR = method(GuiAnimatorPanel.class, "updateEditor");
    private static boolean warned;

    private UndoHistory() {}

    public static void before(GuiAnimatorPanel panel, String group) {
        if (panel == null || panel.isPlaying()) return;
        Record record = getRecord(panel);
        if (record == null) return;

        History history = history(panel, record);
        long now = System.currentTimeMillis();
        if (history.batchDepth != 0) return;
        Snapshot current = capture(record);
        if (current == null) return;
        guard(history, current);
        boolean continuous = group.equals("pose") || group.equals("transition");
        if (continuous) {
            try { group += ":" + TICK.getInt(panel) + ":" + LIMB.get(panel); }
            catch (IllegalAccessException e) { return; }
        }
        if (continuous && history.pending != null && group.equals(history.group) && now - history.lastChange <= GROUP_WINDOW_MS) return;
        commitPending(history, current);
        history.pending = current;
        history.group = group;
        history.lastChange = now;
    }

    public static void finish(GuiAnimatorPanel panel) {
        if (panel == null) return;
        Record record = getRecord(panel);
        if (record == null) return;
        History history = history(panel, record);
        if (history.pending != null && history.batchDepth == 0) {
            history.expected = capture(record);
            history.lastChange = System.currentTimeMillis();
        }
    }

    public static void beginBatch(mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.GuiRecordTimeline timeline) {
        if (timeline.panel.animator.isVisible()) beginBatch(timeline.panel.animator);
    }

    public static void endBatch(mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.GuiRecordTimeline timeline) {
        if (timeline.panel.animator.isVisible()) endBatch(timeline.panel.animator);
    }

    public static void beginBatch(GuiAnimatorPanel panel) {
        Record r = getRecord(panel);
        if (r == null || panel.isPlaying()) return;
        History h = history(panel, r);
        if (h.batchDepth == 0) before(panel, "discrete");
        h.batchDepth++;
    }

    public static void endBatch(GuiAnimatorPanel panel) {
        Record r = getRecord(panel);
        if (r == null) return;
        History h = history(panel, r);
        if (h.batchDepth > 0 && --h.batchDepth == 0) finish(panel);
    }

    private static void guard(History history, Snapshot current) {
        // A record replacement or an edit outside this Animator is not ours to reverse.
        if (history.expected != null && !history.expected.same(current)) {
            history.pending = null;
            history.undo.clear();
            history.redo.clear();
        }
        history.expected = current;
    }

    public static boolean handleKeyTyped(GuiAnimatorPanel panel, GuiContext context) {
        if (panel == null || context == null || panel.isPlaying() || context.activeElement instanceof GuiBaseTextElement) {
            return false;
        }

        boolean control = Keyboard.isKeyDown(Keyboard.KEY_LCONTROL) || Keyboard.isKeyDown(Keyboard.KEY_RCONTROL);
        if (!control) return false;

        boolean shift = Keyboard.isKeyDown(Keyboard.KEY_LSHIFT) || Keyboard.isKeyDown(Keyboard.KEY_RSHIFT);
        if (context.keyCode == Keyboard.KEY_Z) {
            return shift ? redo(panel) : undo(panel);
        }
        return context.keyCode == Keyboard.KEY_Y && redo(panel);
    }

    public static boolean undo(GuiAnimatorPanel panel) {
        Record record = getRecord(panel);
        if (record == null) return false;
        History history = history(panel, record);
        Snapshot current = capture(record);
        if (current == null) return false;
        guard(history, current);
        commitPending(history, current);
        if (history.undo.isEmpty()) return false;

        Snapshot target = history.undo.peekLast();
        if (!restore(panel, record, current, target)) return false;
        history.expected = target;
        history.undo.removeLast();
        push(history.redo, current);
        return true;
    }

    public static boolean redo(GuiAnimatorPanel panel) {
        Record record = getRecord(panel);
        if (record == null) return false;
        History history = history(panel, record);
        if (history.pending != null) {
            Snapshot current = capture(record);
            if (current == null) return false;
            guard(history, current);
            commitPending(history, current);
        }
        if (history.redo.isEmpty()) return false;

        Snapshot current = capture(record);
        if (current == null) return false;
        guard(history, current);
        if (history.redo.isEmpty()) return false;
        Snapshot target = history.redo.peekLast();
        if (!restore(panel, record, current, target)) return false;
        history.expected = target;
        history.redo.removeLast();
        push(history.undo, current);
        return true;
    }

    private static History history(GuiAnimatorPanel panel, Record record) {
        History history = HISTORIES.get(panel);
        if (history == null || history.record != record) {
            history = new History(record);
            HISTORIES.put(panel, history);
        }
        return history;
    }

    private static void commitPending(History history, Snapshot current) {
        if (history.pending != null && !history.pending.same(current)) {
            push(history.undo, history.pending);
            history.redo.clear();
        }
        history.pending = null;
        history.group = null;
    }

    private static void push(Deque<Snapshot> stack, Snapshot snapshot) {
        stack.addLast(snapshot);
        while (stack.size() > MAX_HISTORY) stack.removeFirst();
    }

    private static Snapshot capture(Record record) {
        try {
            List<List<Entry>> actions = new ArrayList<List<Entry>>(record.actions.size());
            for (List<Action> frame : record.actions) {
                if (frame == null) {
                    actions.add(null);
                    continue;
                }
                List<Entry> copy = new ArrayList<Entry>(frame.size());
                for (Action action : frame) {
                    NBTTagCompound tag = new NBTTagCompound();
                    action.toNBT(tag);
                    byte type = ActionRegistry.getType(action);
                    if (type == -1) throw new IllegalStateException("Unregistered recording action: " + action.getClass().getName());
                    copy.add(new Entry(type, tag));
                }
                actions.add(copy);
            }
            return new Snapshot(actions);
        } catch (Exception e) {
            warn("Could not snapshot recording actions", e);
            return null;
        }
    }

    private static boolean sameEntry(Entry a, Entry b) {
        return a.type == b.type && a.tag.equals(b.tag);
    }

    private static boolean restore(GuiAnimatorPanel panel, Record record, Snapshot current, Snapshot target) {
        if (current.actions.size() != target.actions.size()) return false;
        List<List<Action>> materialized;
        try { materialized = target.materialize(); }
        catch (Exception e) { warn("Could not restore recording actions", e); return false; }
        for (int t = 0; t < target.actions.size(); t++) {
            List<Entry> old = current.actions.get(t), next = target.actions.get(t);
            int n = old == null ? 0 : old.size(), m = next == null ? 0 : next.size();
            if (n == m) {
                for (int i = 0; i < n; i++) if (!sameEntry(old.get(i), next.get(i))) {
                    ServerHandlerActionsChange.editAction(materialized.get(t).get(i), record, t, i);
                }
                continue;
            }
            int first = 0, tail = 0;
            while (first < Math.min(n, m) && sameEntry(old.get(first), next.get(first))) first++;
            while (tail < Math.min(n, m) - first && sameEntry(old.get(n-1-tail), next.get(m-1-tail))) tail++;
            if (first < n-tail) {
                List<Boolean> mask = new ArrayList<Boolean>(Collections.nCopies(n, false));
                for (int i=first; i<n-tail; i++) mask.set(i, true);
                ServerHandlerActionsChange.deleteActions(record, t, Collections.singletonList(mask));
            }
            if (first < m-tail) {
                List<Action> insert = materialized.get(t).subList(first, m-tail);
                ServerHandlerActionsChange.addActions(Collections.singletonList(insert), record, t, first);
            }
        }
        refresh(panel, record);
        return true;
    }

    private static void refresh(GuiAnimatorPanel panel, Record record) {
        try {
            int tick = TICK.getInt(panel);
            if (tick < 0) {
                GuiRecordingEditorPanel editor = panel.panel;
                tick = editor.timeline.getCurrentTick();
                if (tick >= 0) TICK.setInt(panel, tick);
            }
            KEY.set(panel, tick >= 0 ? PoseKeyframes.findKey(record, tick) : null);
            DIRTY.setBoolean(panel, false);
            REBUILD.setBoolean(panel, true);
            if (tick >= 0 && !record.actions.isEmpty()) UPDATE_EDITOR.invoke(panel);
            panel.panel.timeline.refresh();
        } catch (Exception e) {
            warn("Could not refresh animator after history restore", e);
        }
    }

    private static Record getRecord(GuiAnimatorPanel panel) {
        try {
            return (Record) RECORD.get(panel);
        } catch (Exception e) {
            warn("Could not access animator recording", e);
            return null;
        }
    }

    private static Field field(Class<?> type, String name) {
        try {
            Field field = type.getDeclaredField(name);
            field.setAccessible(true);
            return field;
        } catch (Exception e) {
            warn("Animator history field is unavailable: " + name, e);
            return null;
        }
    }

    private static Method method(Class<?> type, String name) {
        try {
            Method method = type.getDeclaredMethod(name);
            method.setAccessible(true);
            return method;
        } catch (Exception e) {
            warn("Animator history method is unavailable: " + name, e);
            return null;
        }
    }

    private static void warn(String message, Exception e) {
        if (!warned) {
            warned = true;
            System.err.println("[Blockbuster animator undo] " + message);
            e.printStackTrace();
        }
    }

    private static final class History {
        private final Record record;
        private final Deque<Snapshot> undo = new ArrayDeque<Snapshot>();
        private final Deque<Snapshot> redo = new ArrayDeque<Snapshot>();
        private Snapshot pending, expected;
        private int batchDepth;
        private String group;
        private long lastChange;

        private History(Record record) {
            this.record = record;
        }
    }

    private static final class Snapshot {
        private final List<List<Entry>> actions;

        private Snapshot(List<List<Entry>> actions) {
            this.actions = actions;
        }

        private boolean same(Snapshot other) {
            if (other == null || actions.size() != other.actions.size()) return false;
            for (int tick = 0; tick < actions.size(); tick++) {
                List<Entry> left = actions.get(tick);
                List<Entry> right = other.actions.get(tick);
                if (left == null || left.isEmpty() || right == null || right.isEmpty()) {
                    if (!(left == null || left.isEmpty()) || !(right == null || right.isEmpty())) return false;
                    continue;
                }
                if (left.size() != right.size()) return false;
                for (int i = 0; i < left.size(); i++) {
                    Entry a = left.get(i);
                    Entry b = right.get(i);
                    if (a.type != b.type || !a.tag.equals(b.tag)) return false;
                }
            }
            return true;
        }

        private List<List<Action>> materialize() throws Exception {
            List<List<Action>> copy = new ArrayList<List<Action>>(actions.size());
            for (List<Entry> frame : actions) {
                if (frame == null) {
                    copy.add(null);
                    continue;
                }
                List<Action> actions = new ArrayList<Action>(frame.size());
                for (Entry entry : frame) {
                    Action action = ActionRegistry.fromType(entry.type);
                    action.fromNBT(entry.tag.func_74737_b());
                    actions.add(action);
                }
                copy.add(actions);
            }
            return copy;
        }
    }

    private static final class Entry {
        private final byte type;
        private final NBTTagCompound tag;

        private Entry(byte type, NBTTagCompound tag) {
            this.type = type;
            this.tag = tag;
        }
    }
}
