package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

final class TimelineMetrics {
    private static final int TICKS_PER_SECOND = 20;

    private TimelineMetrics() {
    }

    static double secondsAtTick(int tick) {
        return Math.max(0, tick) / (double) TICKS_PER_SECOND;
    }

    static int tickStartX(int originX, int tickWidth, int tick) {
        long x = (long) originX + (long) tickWidth * tick;
        return (int) Math.max(Integer.MIN_VALUE, Math.min(Integer.MAX_VALUE, x));
    }

    static int firstVisibleTick(int scrollOffset, int tickWidth, int frameCount) {
        if (tickWidth <= 0 || frameCount <= 0) return 0;
        return Math.max(0, Math.min(frameCount, Math.max(0, scrollOffset) / tickWidth));
    }

    static int visibleTickEnd(int scrollOffset, int viewportWidth, int tickWidth, int frameCount) {
        if (tickWidth <= 0 || viewportWidth <= 0 || frameCount <= 0) return 0;
        long right = (long) Math.max(0, scrollOffset) + viewportWidth;
        long end = (right + tickWidth - 1) / tickWidth;
        return (int) Math.max(firstVisibleTick(scrollOffset, tickWidth, frameCount),
                Math.min(frameCount, end));
    }

    static int markerScanStart(int firstVisibleTick, int maxLookbackTicks) {
        return Math.max(0, firstVisibleTick - Math.max(0, maxLookbackTicks));
    }

    static int arrivalTick(int startTick, int duration, int frameCount) {
        if (startTick < 0 || duration < 0 || frameCount <= 0) return -1;
        long arrival = (long) startTick + duration;
        return arrival < frameCount ? (int) arrival : -1;
    }
}
