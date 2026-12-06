package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

import org.junit.Test;

import static org.junit.Assert.assertEquals;

public class TimelineMetricsTest {
    @Test
    public void convertsMinecraftTicksToSeconds() {
        assertEquals(0.0, TimelineMetrics.secondsAtTick(0), 0.0001);
        assertEquals(0.5, TimelineMetrics.secondsAtTick(10), 0.0001);
        assertEquals(1.0, TimelineMetrics.secondsAtTick(20), 0.0001);
        assertEquals(0.0, TimelineMetrics.secondsAtTick(-4), 0.0001);
    }

    @Test
    public void mapsTicksToScrolledTimelineCoordinates() {
        assertEquals(110, TimelineMetrics.tickStartX(100, 34, 2));
        assertEquals(-24, TimelineMetrics.tickStartX(10, 17, -2));
    }
}
