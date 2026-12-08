package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

/** Continuous viewport coordinates; recording edits always resolve to integer ticks. */
final class TimelineMetrics {
    int count = 1;
    double first, span = 1;

    void fit(int count) {
        this.count = Math.max(1, count);
        first = 0;
        span = maxSpan();
    }
    double maxSpan() { return Math.max(1, count - 1); }
    void pan(double start) { first = clamp(start, 0, maxSpan() - span); }
    void zoom(double factor, double fraction) {
        fraction = clamp(fraction, 0, 1);
        double anchor = first + fraction * span;
        span = clamp(span * factor, Math.min(4, maxSpan()), maxSpan());
        pan(anchor - fraction * span);
    }
    void reveal(int tick) {
        if (tick < first || tick > first + span) pan(tick - span * .25);
    }
    int tick(int x, int left, int width) {
        return (int) clamp(Math.round(first + (x-left) * span / Math.max(1,width)), 0, count-1);
    }
    int x(int tick, int left, int width) {
        return (int) clamp(Math.round(left + (tick-first) * width / span), -1000000, 1000000);
    }
    static int step(double ticksPerLabel) {
        for (long p = 1; p < Integer.MAX_VALUE; p *= 10) {
            for (int m : new int[]{1,2,5}) if (p*m >= ticksPerLabel) return (int)Math.min(Integer.MAX_VALUE,p*m);
        }
        return Integer.MAX_VALUE;
    }
    static double clamp(double v, double lo, double hi) { return Math.max(lo, Math.min(v,hi)); }
}
