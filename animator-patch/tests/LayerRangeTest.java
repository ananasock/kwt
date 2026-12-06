import mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator.LayerRange;

public final class LayerRangeTest {
    public static void main(String[] args) {
        LayerRange range = LayerRange.inclusive(5, 7);
        check(range.length() == 3, "inclusive length");
        check(range.sourceTick(0) == 5 && range.sourceTick(2) == 7, "source mapping");
        check(range.destinationTick(10, 2) == 12, "one-to-one destination mapping");
        check(range.fitsAt(10, 13), "exact destination fit");
        check(!range.fitsAt(10, 12), "short destination rejection");
        check(range.restoreTick(10, 13) == -1, "restore at recording end is unnecessary");
        check(range.restoreTick(10, 14) == 13, "bounded layer has one restore tick");
        check(!range.fitsAt(Integer.MAX_VALUE, Integer.MAX_VALUE), "overflow-safe destination bounds");
        rejects(-1, 1);
        rejects(2, 1);
        rejects(0, LayerRange.MAX_FRAMES);
        System.out.println("LayerRangeTest passed");
    }

    private static void rejects(int start, int end) {
        try {
            LayerRange.inclusive(start, end);
            throw new AssertionError("Expected invalid range rejection");
        } catch (IllegalArgumentException expected) {
            // Expected invalid input.
        }
    }

    private static void check(boolean value, String name) {
        if (!value) throw new AssertionError(name);
    }
}
