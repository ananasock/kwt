package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.Deque;
import java.util.Map;

import mchorse.blockbuster.recording.actions.Action;
import mchorse.blockbuster.recording.actions.ActionRegistry;
import mchorse.blockbuster.recording.data.Record;
import net.minecraft.nbt.NBTTagCompound;

public class UndoHistoryTest {
    public static void main(String[] args) throws Exception {
        ActionRegistry.register("undo_history_test", TestAction.class);
        GuiAnimatorPanel panel = allocatePanel();
        Record record = (Record) allocate(Record.class);
        record.actions = new java.util.ArrayList<java.util.List<Action>>();
        TestAction action = new TestAction();
        record.actions.add(new java.util.ArrayList<Action>());
        record.actions.get(0).add(action);
        field(GuiAnimatorPanel.class, "record").set(panel, record);

        UndoHistory.before(panel, "pose");
        action.value = 1;
        UndoHistory.finish(panel);
        UndoHistory.before(panel, "pose");
        action.value = 2;
        UndoHistory.finish(panel);
        UndoHistory.before(panel, "transition");
        equal(1, undoSize(panel), "continuous pose edits should form one history entry");

        UndoHistory.finish(panel);
        UndoHistory.before(panel, "body-part");
        equal(1, undoSize(panel), "a no-op edit should not create an entry");

        action.value = 3;
        UndoHistory.finish(panel);
        UndoHistory.before(panel, "interpolation");
        equal(2, undoSize(panel), "a distinct edit should create a second entry");

        UndoHistory.beginBatch(panel);
        action.value = 4;
        UndoHistory.endBatch(panel);
        UndoHistory.beginBatch(panel);
        action.value = 5;
        UndoHistory.endBatch(panel);
        UndoHistory.before(panel, "pose");
        equal(4, undoSize(panel), "two consecutive layer bakes must be two commands");

        action.value = 50; // unrelated edit outside the Animator
        UndoHistory.before(panel, "transition");
        equal(0, undoSize(panel), "must not overwrite edits outside history");
    }

    private static GuiAnimatorPanel allocatePanel() throws Exception {
        return (GuiAnimatorPanel) allocate(GuiAnimatorPanel.class);
    }

    private static Object allocate(Class<?> targetClass) throws Exception {
        Class<?> type = Class.forName("sun.misc.Unsafe");
        Field unsafeField = type.getDeclaredField("theUnsafe");
        unsafeField.setAccessible(true);
        Object unsafe = unsafeField.get(null);
        Method allocate = type.getMethod("allocateInstance", Class.class);
        return allocate.invoke(unsafe, targetClass);
    }

    private static int undoSize(GuiAnimatorPanel panel) throws Exception {
        Field historiesField = field(UndoHistory.class, "HISTORIES");
        Map<?, ?> histories = (Map<?, ?>) historiesField.get(null);
        Object history = histories.get(panel);
        Field undoField = field(history.getClass(), "undo");
        return ((Deque<?>) undoField.get(history)).size();
    }

    private static Field field(Class<?> type, String name) throws Exception {
        Field field = type.getDeclaredField(name);
        field.setAccessible(true);
        return field;
    }

    private static void equal(int expected, int actual, String message) {
        if (expected != actual) throw new AssertionError(message + ": expected " + expected + ", got " + actual);
    }

    public static class TestAction extends Action {
        private int value;

        @Override
        public void toNBT(NBTTagCompound tag) {
            super.toNBT(tag);
            tag.func_74768_a("undo_value", value);
        }

        @Override
        public void fromNBT(NBTTagCompound tag) {
            super.fromNBT(tag);
            value = tag.func_74762_e("undo_value");
        }
    }
}
