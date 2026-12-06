package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

public class TimelineMetricsTest {
    public static void main(String[] args) {
        equal(0.0, TimelineMetrics.secondsAtTick(0));
        equal(0.5, TimelineMetrics.secondsAtTick(10));
        equal(1.0, TimelineMetrics.secondsAtTick(20));
        equal(0.0, TimelineMetrics.secondsAtTick(-4));
        equal(168, TimelineMetrics.tickStartX(100, 34, 2));
        equal(-24, TimelineMetrics.tickStartX(10, 17, -2));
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
