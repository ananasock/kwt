package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

final class TimelineMetrics {
    private static final int TICKS_PER_SECOND = 20;

    private TimelineMetrics() {
    }

    static double secondsAtTick(int tick) {
        return Math.max(0, tick) / (double) TICKS_PER_SECOND;
    }

    static int tickStartX(int originX, int tickWidth, int tick) {
        return originX + tickWidth * tick;
    }
}
