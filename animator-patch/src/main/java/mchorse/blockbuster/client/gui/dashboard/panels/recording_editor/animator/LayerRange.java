package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

/** Inclusive, one-to-one range mapping for a bounded baked layer. */
public final class LayerRange {
    public static final int MAX_FRAMES = 1200;

    public final int start;
    public final int end;

    private LayerRange(int start, int end) {
        this.start = start;
        this.end = end;
    }

    public static LayerRange inclusive(int start, int end) {
        long length = (long) end - start + 1L;
        if (start < 0 || end < start || length > MAX_FRAMES) {
            throw new IllegalArgumentException("Invalid or oversized layer range");
        }
        return new LayerRange(start, end);
    }

    public int length() {
        return this.end - this.start + 1;
    }

    public int sourceTick(int offset) {
        checkOffset(offset);
        return this.start + offset;
    }

    public int destinationTick(int destinationStart, int offset) {
        checkOffset(offset);
        long tick = (long) destinationStart + offset;
        if (destinationStart < 0 || tick > Integer.MAX_VALUE) {
            throw new IllegalArgumentException("Invalid destination tick");
        }
        return (int) tick;
    }

    public boolean fitsAt(int destinationStart, int timelineLength) {
        return destinationStart >= 0 && timelineLength >= 0
            && (long) destinationStart + this.length() <= timelineLength;
    }

    public int restoreTick(int destinationStart, int timelineLength) {
        long tick = (long) destinationStart + this.length();
        return this.fitsAt(destinationStart, timelineLength) && tick < timelineLength ? (int) tick : -1;
    }

    private void checkOffset(int offset) {
        if (offset < 0 || offset >= this.length()) {
            throw new IllegalArgumentException("Layer offset out of range");
        }
    }
}
