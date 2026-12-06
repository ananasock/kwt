package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

public class TimelineMetricsTest {
    public static void main(String[] args) {
        equal(0.0, TimelineMetrics.secondsAtTick(0));
        equal(0.5, TimelineMetrics.secondsAtTick(10));
        equal(1.0, TimelineMetrics.secondsAtTick(20));
        equal(0.0, TimelineMetrics.secondsAtTick(-4));
        equal(168, TimelineMetrics.tickStartX(100, 34, 2));
        equal(-24, TimelineMetrics.tickStartX(10, 17, -2));
        equal(15, TimelineMetrics.firstVisibleTick(300, 20, 100000));
        equal(19, TimelineMetrics.visibleTickEnd(300, 80, 20, 100000));
        equal(0, TimelineMetrics.firstVisibleTick(-20, 20, 100000));
        equal(100, TimelineMetrics.visibleTickEnd(1990, 80, 20, 100));
        equal(499, TimelineMetrics.markerScanStart(699, 200));
        equal(0, TimelineMetrics.markerScanStart(99, 200));
        equal(30, TimelineMetrics.arrivalTick(10, 20, 100));
        equal(10, TimelineMetrics.arrivalTick(10, 0, 100));
        equal(-1, TimelineMetrics.arrivalTick(90, 20, 100));
    }

    private static void equal(double expected, double actual) {
        if (Math.abs(expected - actual) > 0.0001) {
            throw new AssertionError("Expected " + expected + " but got " + actual);
        }
    }

    private static void equal(int expected, int actual) {
        if (expected != actual) {
            throw new AssertionError("Expected " + expected + " but got " + actual);
        }
    }
}
