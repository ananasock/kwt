package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

public class TimelineMetricsTest {
    public static void main(String[] args) {
        TimelineMetrics v=new TimelineMetrics();
        v.fit(97);
        equal(0,v.tick(100,100,480)); equal(96,v.tick(580,100,480));
        equal(340,v.x(48,100,480));
        v.zoom(.5,.25);
        equal(48,v.span); equal(12,v.first);
        equal(24,v.tick(220,100,480)); // the tick under the pointer stays put
        v.pan(-100); equal(0,v.first);
        v.pan(900); equal(48,v.first);
        v.reveal(24); equal(12,v.first);
        v.fit(1); v.zoom(.2,.9);
        equal(0,v.tick(940,100,400)); equal(0,v.first); equal(1,v.span);
        v.fit(2_000_001); equal(2_000_000,v.tick(501,1,500));
        equal(10,TimelineMetrics.step(6)); equal(20,TimelineMetrics.step(19)); equal(1,TimelineMetrics.step(.3));
    }
    private static void equal(double a,double b) {
        if (Math.abs(a-b)>1e-8) throw new AssertionError(a+" != "+b);
    }
}
