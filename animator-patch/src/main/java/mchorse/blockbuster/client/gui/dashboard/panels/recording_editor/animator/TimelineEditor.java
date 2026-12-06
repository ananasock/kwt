package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

import java.util.*;
import mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.GuiRecordingEditorPanel;
import mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.GuiRecordTimeline;
import mchorse.blockbuster.recording.actions.Action;
import mchorse.blockbuster.recording.actions.MorphAction;
import mchorse.blockbuster.recording.data.Record;
import mchorse.mclib.client.gui.framework.elements.utils.GuiContext;
import mchorse.mclib.client.gui.utils.Area;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.FontRenderer;
import net.minecraft.client.gui.Gui;
import net.minecraft.client.resources.I18n;
import org.lwjgl.input.Keyboard;

public final class TimelineEditor {
    private static final int BG=0xFF171D27, HEADER=0xFF242D39, GUTTER=0xFF202834,
            ROW=0xFF1B222E, GRID=0xFF303B49, EDGE=0xFF3C4958, TEXT=0xFFEAF0F4,
            MUTED=0xFFA9B9C8, TIME=0xFF64E4C6, GOLD=0xFFFFCA70, BLUE=0xFF86B3FF,
            PURPLE=0xFFD0ABFF, HOVER=0xFF3B4A5C;
    private static final int NONE=0, SCRUB=1, MOVE=2, PAN=3, NAV=4;
    private static final Map<GuiRecordTimeline,State> VIEWS = new WeakHashMap<>();

    private static final class State {
        Record record;
        TimelineIndex index;
        final TimelineMetrics view = new TimelineMetrics();
        int drag, downX, key, target, lastCursor=-1;
        double origin;
    }

    private static final class Box {
        final int x,y,r,b,plot,end,w,head,ruler,nav,footer,keyMid,blendMid,eventMid,rows;
        final int prev,play,next,time,minus,plus,fit;
        final boolean compact;
        Box(Area a, boolean events) {
            x=a.x; y=a.y; r=a.ex(); b=a.ey();
            compact=a.w<390;
            plot=x+(compact ? 65 : 98); end=Math.max(plot+1,r-9); w=end-plot;
            head=y+(a.h<90 ? 18 : 22); ruler=head+(a.h<90 ? 13 : 17);
            footer=b-(a.h<90 ? 12 : 15); nav=footer-6;
            rows=events ? 3 : 2;
            keyMid=mid(0); blendMid=mid(1); eventMid=mid(2);
            prev=plot; play=prev+16; next=play+20; time=next+20;
            fit=r-(compact ? 30 : 39); plus=fit-18; minus=plus-18;
        }
        int line(int n) { return ruler + (nav-ruler)*n/rows; }
        int mid(int n) { return (line(n)+line(n+1))/2; }
        boolean hit(int mx,int my,int left,int width) { return mx>=left && mx<left+width && my>=y+2 && my<head-2; }
        double fraction(int mx) { return TimelineMetrics.clamp((mx-plot)/(double)w,0,1); }
    }

    public static boolean active(GuiRecordingEditorPanel p) {
        return p != null && p.animator != null && p.animator.isVisible();
    }
    public static boolean active(GuiRecordTimeline t) { return active(t.panel); }

    public static void layout(GuiRecordingEditorPanel p) {
        if (p.timeline==null || p.animator==null) return;
        boolean animator=active(p);
        int height=animator ? (p.area.h>=350 ? 117 : p.area.h>=280 ? 100 : 83) : 80;
        int inset=animator ? 4 : 20;
        // The parent has resolved its new area; child flexes may still use the previous height.
        if (p.timeline.area.h==height && p.timeline.area.x==p.area.x+inset
                && p.timeline.area.w==p.area.w-2*inset) return;
        p.timeline.flex().x(inset).y(1F,-height).w(1F,-2*inset).h(height);
        p.animator.flex().h(1F,-height);
        p.timeline.resize();
        p.animator.resize();
        if (p.records!=null) p.records.resize();
    }
    public static void relayout(GuiRecordingEditorPanel p) {
        invalidate(p.timeline);
        State s=VIEWS.get(p.timeline);
        if (s!=null) s.drag=NONE;
        p.resize();
    }
    public static void hideOldTransport(GuiAnimatorPanel p) { p.controls.setVisible(false); }
    public static void invalidate(GuiRecordTimeline t) {
        State s=VIEWS.get(t);
        if (s!=null) s.index=null;
    }

    private static State state(GuiRecordTimeline t) {
        State s=VIEWS.computeIfAbsent(t,k->new State());
        Record r=t.panel.record;
        int count=r==null ? 1 : Math.max(1,r.actions.size());
        if (r!=s.record || count!=s.view.count) {
            s.record=r; s.index=null; s.drag=NONE; s.lastCursor=-1; s.view.fit(count);
        }
        if (s.index==null && r!=null) s.index=new TimelineIndex(r);
        return s;
    }
    private static Box box(GuiRecordTimeline t, State s) {
        return new Box(t.area,s.index!=null && !s.index.events.isEmpty());
    }
    private static int cursor(GuiRecordTimeline t) { return Math.max(0,t.getCurrentTick()); }
    private static void seek(GuiRecordTimeline t,int tick) {
        if (tick!=t.getCurrentTick() || t.panel.animator.isPlaying()) t.panel.jumpTo(tick);
    }

    public static void jumpToKey(GuiRecordingEditorPanel p,int direction) {
        State s=state(p.timeline);
        if (s.index==null) return;
        Integer at=direction<0 ? s.index.keys.lowerKey(cursor(p.timeline)) : s.index.keys.higherKey(cursor(p.timeline));
        if (at!=null) p.jumpTo(at);
    }
    public static boolean keyTyped(GuiRecordTimeline t,GuiContext c) {
        if (c.activeElement!=null || c.hasContextMenu() || t.panel.animator.isPlaying()) return false;
        if (c.keyCode==Keyboard.KEY_DELETE && PoseKeyframes.findKey(t.panel.record,cursor(t))!=null) {
            t.panel.animator.removeKey();
            return true;
        }
        return false;
    }

    public static boolean mouseClicked(GuiRecordTimeline t, GuiContext c) {
        if (!t.area.isInside(c) || t.panel.record==null) return false;
        State s=state(t); Box b=box(t,s);
        int x=c.mouseX,y=c.mouseY;
        if (c.mouseButton==2 && x>=b.plot) {
            s.drag=PAN; s.downX=x; s.origin=s.view.first;
            return true;
        }
        if (c.mouseButton!=0) return false;
        if (y<b.head) {
            if (b.hit(x,y,b.prev,16)) jumpToKey(t.panel,-1);
            else if (b.hit(x,y,b.play,20)) t.panel.animator.togglePlay();
            else if (b.hit(x,y,b.next,16)) jumpToKey(t.panel,1);
            else if (x>=b.time && x<b.minus) s.view.pan(cursor(t)-s.view.span/2);
            else if (b.hit(x,y,b.fit,b.r-b.fit-3)) s.view.fit(s.view.count);
            else if (b.hit(x,y,b.minus,18) || b.hit(x,y,b.plus,18)) {
                double f=(cursor(t)-s.view.first)/s.view.span;
                s.view.zoom(x<b.plus ? 2 : .5,f);
            }
            return true;
        }
        if (x<b.plot || x>b.end || y>=b.footer || t.panel.record.actions.isEmpty()) return true;
        if (y>=b.nav) {
            s.drag=NAV; drag(t,s,b,x);
            return true;
        }
        int at=s.view.tick(x,b.plot,b.w);
        Integer key=y>=b.ruler && y<b.line(1) ? nearest(s.index.keys.navigableKeySet(),s,b,x) : null;
        if (b.rows==3 && y>=b.line(2) && y<b.nav) {
            Integer event=nearest(s.index.events,s,b,x);
            if (event!=null) at=event;
        }
        s.downX=x;
        if (key!=null) {
            seek(t,key);
            s.key=key; s.target=key; s.drag=MOVE;
        } else {
            s.drag=SCRUB; seek(t,at);
        }
        return true;
    }

    public static void mouseReleased(GuiRecordTimeline t, GuiContext c) {
        State s=VIEWS.get(t);
        if (s==null || s.drag==NONE) return;
        if (t.panel.record!=s.record) { s.drag=NONE; return; }
        if (s.drag==MOVE && Math.abs(c.mouseX-s.downX)>=3 && s.index!=null) {
            drag(t,s,box(t,s),c.mouseX);
            moveKey(t,s);
        }
        s.drag=NONE;
    }

    public static boolean mouseScrolled(GuiRecordTimeline t, GuiContext c) {
        if (!t.area.isInside(c) || c.mouseWheel==0 || t.panel.record==null) return false;
        State s=state(t); Box b=box(t,s);
        if (Keyboard.isKeyDown(Keyboard.KEY_LSHIFT) || Keyboard.isKeyDown(Keyboard.KEY_RSHIFT)) {
            s.view.pan(s.view.first+(c.mouseWheel<0 ? -1 : 1)*Math.max(1,s.view.span/6));
        } else s.view.zoom(c.mouseWheel<0 ? .7 : 1/.7,b.fraction(c.mouseX));
        return true;
    }

    private static void drag(GuiRecordTimeline t,State s,Box b,int mx) {
        if (s.drag==SCRUB) seek(t,s.view.tick(mx,b.plot,b.w));
        else if (s.drag==MOVE && Math.abs(mx-s.downX)>=3)
            s.target=s.index.limitMove(s.key,s.view.tick(mx,b.plot,b.w),s.view.count);
        else if (s.drag==PAN) s.view.pan(s.origin-(mx-s.downX)*s.view.span/b.w);
        else if (s.drag==NAV) s.view.pan(b.fraction(mx)*s.view.maxSpan()-s.view.span*.5);
    }

    private static void moveKey(GuiRecordTimeline t,State s) {
        if (s.target==s.key) return;
        PoseKeyframes.Key k=s.index.keys.get(s.key);
        if (k==null || s.record.getActionIndex(k.tick,k.action)<0) return;
        int morphCount=0;
        for (Action a:s.record.actions.get(k.tick)) if (a instanceof MorphAction) morphCount++;
        if (morphCount!=1) return; // preserve same-tick morph ordering
        GuiAnimatorPanel p=t.panel.animator;
        p.flush();
        UndoHistory.beginBatch(p);
        try {
            PoseKeyframes.SERVER.remove(s.record,k.tick,k.action);
            PoseKeyframes.SERVER.add(s.record,k.tick+s.target-s.key,k.action);
            p.onShow();
            t.refresh();
            seek(t,s.target);
        } finally { UndoHistory.endBatch(p); }
    }

    private static Integer nearest(NavigableSet<Integer> markers,State s,Box b,int mx) {
        int tick=s.view.tick(mx,b.plot,b.w);
        Integer lo=markers.floor(tick),hi=markers.ceiling(tick);
        int ld=lo==null ? Integer.MAX_VALUE : Math.abs(s.view.x(lo,b.plot,b.w)-mx);
        int hd=hi==null ? Integer.MAX_VALUE : Math.abs(s.view.x(hi,b.plot,b.w)-mx);
        return Math.min(ld,hd)>5 ? null : ld<=hd ? lo : hi;
    }

    public static void draw(GuiRecordTimeline t,GuiContext c) {
        State s=state(t); Box b=box(t,s);
        if (s.record==null || b.r-b.x<140 || b.b-b.y<40) return;
        int at=cursor(t);
        if (s.lastCursor!=at && s.drag==NONE) s.view.reveal(at);
        s.lastCursor=at;
        if (s.drag!=NONE) drag(t,s,b,c.mouseX);
        at=cursor(t);
        FontRenderer f=Minecraft.func_71410_x().field_71466_p;
        rect(b.x,b.y,b.r,b.b,BG);
        rect(b.x,b.y,b.r,b.head,HEADER);
        rect(b.x,b.head,b.plot,b.nav,GUTTER);
        for (int i=0;i<b.rows;i++) {
            rect(b.plot,b.line(i),b.r,b.line(i+1),i%2==0 ? ROW : BG);
            rect(b.x,b.line(i),b.r,b.line(i)+1,GRID);
        }
        rect(b.x,b.y,b.r,b.y+1,EDGE);
        header(t,s,b,c,f,at);
        int stage=LayerTools.stage(t.panel.animator);
        int start=LayerTools.clipStart(t.panel.animator,s.record,at);
        if (start>=0) {
            int end=LayerTools.clipEnd(t.panel.animator,at);
            int l=Math.max(b.plot,s.view.x(Math.min(start,end),b.plot,b.w));
            int r=Math.min(b.end,s.view.x(Math.max(start,end),b.plot,b.w));
            if (l<=r) { rect(l,b.head,r+1,b.nav,0x304D9CC2); rect(l,b.head,r+1,b.head+2,BLUE); }
        }
        ruler(s,b,f);
        trackName(f,b,b.keyMid,b.compact ? "keys" : "poses",GOLD,true);
        trackName(f,b,b.blendMid,b.compact ? "blends" : "transitions",BLUE,false);
        if (b.rows==3) trackName(f,b,b.eventMid,"events",PURPLE,false);
        int low=(int)Math.floor(s.view.first),high=(int)Math.min(s.view.count-1,Math.ceil(s.view.first+s.view.span));
        Integer preceding=s.index.blends.floorKey(low);
        int previousEnd=-100;
        if (low<=high) {
            for (Map.Entry<Integer,Integer> entry:s.index.blends.subMap(preceding==null?low:preceding,true,high,true).entrySet()) {
                int x=Math.max(b.plot,s.view.x(entry.getKey(),b.plot,b.w));
                int end=Math.min(b.end,s.view.x(entry.getValue(),b.plot,b.w));
                if (end>x && end>previousEnd) {
                    rect(x,b.blendMid-3,end,b.blendMid+3,0xFF465F85);
                    rect(x,b.blendMid-3,end,b.blendMid-2,BLUE);
                    if (end-x>3) rect(end-1,b.blendMid-3,end,b.blendMid+3,BLUE);
                    previousEnd=end;
                }
            }
            markers(s.index.keys.navigableKeySet(),s,b,low,high,b.keyMid,GOLD,true);
            if (b.rows==3) markers(s.index.events,s,b,low,high,b.eventMid,PURPLE,false);
        }
        if (s.index.keys.isEmpty()) text(f,lang("empty"),b.plot+7,b.keyMid-4,b.w-10,MUTED);
        int playX=s.view.x(at,b.plot,b.w);
        if (playX>=b.plot && playX<=b.end) {
            rect(playX,b.head+1,playX+1,b.nav,TIME);
            for (int j=0;j<4;j++) rect(playX-3+j,b.head+1+j,playX+4-j,b.head+2+j,TIME);
            if (s.index.keys.containsKey(at)) diamond(playX,b.keyMid,4,TIME);
        }
        Integer hovered=null;
        if (c.mouseX>=b.plot && c.mouseX<=b.end && c.mouseY>=b.ruler && c.mouseY<b.line(1)) hovered=nearest(s.index.keys.navigableKeySet(),s,b,c.mouseX);
        if (hovered!=null) diamond(s.view.x(hovered,b.plot,b.w),b.keyMid,3,TEXT);
        if (s.drag==MOVE && s.target!=s.key) {
            int x=s.view.x(s.target,b.plot,b.w);
            if (x>=b.plot && x<=b.end) { rect(x,b.ruler,x+1,b.nav,GOLD); diamond(x,b.keyMid,4,TEXT); }
        }
        rect(b.plot,b.nav+1,b.end+1,b.footer-1,0xFF293440);
        int l=b.plot+(int)Math.round(b.w*s.view.first/s.view.maxSpan());
        int r=b.plot+(int)Math.round(b.w*(s.view.first+s.view.span)/s.view.maxSpan());
        rect(l,b.nav+2,Math.min(b.end+1,Math.max(l+2,r)),b.footer-2,s.drag==NAV ? TIME : 0xFF788DA1);
        String hint=stage==1 ? lang("mark_end") : stage==2 ? lang("place") : lang(b.compact ? "hint_short" : "hint");
        if (s.drag==MOVE && s.target!=s.key) hint=lang("moving",s.key,s.target);
        else if (s.drag==MOVE && Math.abs(c.mouseX-s.downX)>=3) hint=lang("blocked");
        else if (hovered!=null) hint=lang("hover_key",hovered);
        else if (c.mouseY>=b.nav && c.mouseY<b.footer && c.mouseX>=b.plot) hint=lang("pan_hint");
        else if (c.mouseY>=b.line(1) && c.mouseY<b.line(2) && c.mouseX>=b.plot) {
            Map.Entry<Integer,Integer> e=s.index.blends.floorEntry(s.view.tick(c.mouseX,b.plot,b.w));
            if (e!=null && s.view.tick(c.mouseX,b.plot,b.w)<=e.getValue()) hint=lang("blend_info",e.getKey(),e.getValue());
        }
        if (b.rows==3 && c.mouseY>=b.line(2) && c.mouseY<b.nav && c.mouseX>=b.plot) {
            Integer event=nearest(s.index.events,s,b,c.mouseX);
            if (event!=null) hint=lang("event_info",event,s.index.eventNames(event,s.record));
        }
        if (s.drag==NONE && c.mouseY>=b.y && c.mouseY<b.head) {
            if (b.hit(c.mouseX,c.mouseY,b.prev,16)) hint=lang("previous");
            if (b.hit(c.mouseX,c.mouseY,b.play,20)) hint=lang("play_hint");
            if (b.hit(c.mouseX,c.mouseY,b.next,16)) hint=lang("next");
            if (c.mouseX>=b.time && c.mouseX<b.minus) hint=lang("recenter");
            if (b.hit(c.mouseX,c.mouseY,b.fit,b.r-b.fit-3)) hint=lang("fit_hint");
        }
        rect(b.x,b.footer,b.r,b.b,0xFF131922);
        text(f,lang("key_count",s.index.keys.size()),b.x+7,b.footer+(b.b-b.footer-8)/2,b.plot-b.x-10,MUTED);
        text(f,hint,b.plot,b.footer+(b.b-b.footer-8)/2,b.w,stage==0 ? MUTED : BLUE);
    }

    private static void markers(NavigableSet<Integer> points,State s,Box b,int low,int high,
                                int y,int color,boolean pose) {
        Integer tick=points.ceiling(low);
        while (tick!=null && tick<=high) {
            int x=s.view.x(tick,b.plot,b.w);
            // A fitted long recording can have many keys in one pixel.
            int cellEnd=Math.min(high,s.view.tick(x+3,b.plot,b.w));
            Integer last=points.floor(cellEnd);
            boolean dense=last!=null && last>tick;
            if (x>=b.plot && x<=b.end) {
                if (pose && !dense) diamond(x,y,3,color);
                else {
                    int right=dense ? Math.max(x+2,s.view.x(last,b.plot,b.w)+1) : x+2;
                    rect(x-1,y-2,Math.min(b.end+1,right),y+3,color);
                }
            }
            tick=points.higher(dense ? last : tick);
        }
    }

    private static void header(GuiRecordTimeline t,State s,Box b,GuiContext c,FontRenderer f,int at) {
        int mid=(b.y+b.head)/2;
        for(int i=0;i<3;i++) rect(b.x+6,mid-5+i*4,b.x+12-i,mid-3+i*4,TIME);
        text(f,lang("title"),b.x+17,mid-4,b.plot-b.x-20,TEXT);
        iconButton(b,c,b.prev,16,mid,-1,false);
        iconButton(b,c,b.play,20,mid,0,t.panel.animator.isPlaying());
        iconButton(b,c,b.next,16,mid,1,false);
        String readout=time(at);
        int w=f.func_78256_a(readout);
        text(f,readout,b.time,mid-4,b.minus-b.time-3,TIME);
        int x=b.time+w+8;
        String tick=lang("tick",at,s.view.count-1);
        if (x+f.func_78256_a(tick)<b.minus-3) {
            text(f,tick,x,mid-4,b.minus-x-3,TEXT); x+=f.func_78256_a(tick)+10;
            text(f,s.record.filename,x,mid-4,b.minus-x-4,MUTED);
        }
        textButton(b,c,f,b.minus,16,mid,"-"); textButton(b,c,f,b.plus,16,mid,"+");
        textButton(b,c,f,b.fit,b.r-b.fit-3,mid,lang("fit"));
    }

    private static void ruler(State s,Box b,FontRenderer f) {
        text(f,lang("time"),b.x+7,(b.head+b.ruler)/2-4,b.plot-b.x-9,MUTED);
        int major=TimelineMetrics.step(s.view.span*48/b.w);
        int minor=major>=5 && major%5==0 ? major/5 : major%2==0 ? major/2 : major;
        long first=(long)Math.ceil(s.view.first/minor)*minor;
        for(long t=first;t<=s.view.first+s.view.span && t<s.view.count;t+=minor) {
            int x=s.view.x((int)t,b.plot,b.w);
            if (t%major!=0) { rect(x,b.ruler-3,x+1,b.ruler,EDGE); continue; }
            rect(x,b.ruler-4,x+1,b.nav,GRID);
            String value=seconds((int)t);
            if (x+f.func_78256_a(value)+4<=b.end) text(f,value,x+3,(b.head+b.ruler)/2-4,b.end-x-3,MUTED);
        }
    }
    private static String time(int t) {
        int seconds=t/20;
        return String.format(Locale.ROOT,"%d:%02d.%02d",seconds/60,seconds%60,(t%20)*5);
    }
    private static String seconds(int tick) {
        int rem=tick%20;
        if (rem==0) return tick/20+"s";
        return tick/20+"."+String.format(Locale.ROOT,"%02d",rem*5).replaceFirst("0$","")+"s";
    }
    private static void trackName(FontRenderer f,Box b,int mid,String key,int color,boolean keyShape) {
        if (keyShape) diamond(b.x+10,mid,3,color); else rect(b.x+7,mid-2,b.x+14,mid+2,color);
        text(f,lang(key),b.x+19,mid-4,b.plot-b.x-21,TEXT);
    }
    private static void iconButton(Box b,GuiContext c,int x,int w,int mid,int kind,boolean playing) {
        rect(x+1,mid-7,x+w-1,mid+7,b.hit(c.mouseX,c.mouseY,x,w) ? HOVER : 0xFF303B49);
        int cx=x+w/2;
        if (kind==0 && playing) { rect(cx-3,mid-3,cx-1,mid+4,TIME);rect(cx+1,mid-3,cx+3,mid+4,TIME);return; }
        int dir=kind<0 ? -1 : 1;
        for (int i=0;i<4;i++) { int xx=cx+dir*(i-2);rect(xx,mid-3+i,xx+1,mid+4-i,kind==0 ? TIME : TEXT); }
        if (kind!=0) rect(cx+dir*3,mid-3,cx+dir*3+1,mid+4,TEXT);
    }
    private static void textButton(Box b,GuiContext c,FontRenderer f,int x,int w,int mid,String label) {
        rect(x+1,mid-7,x+w-1,mid+7,b.hit(c.mouseX,c.mouseY,x,w) ? HOVER : 0xFF303B49);
        text(f,label,x+Math.max(2,(w-f.func_78256_a(label))/2),mid-4,w-3,TEXT);
    }
    private static void diamond(int x,int y,int radius,int color) {
        for (int j=-radius;j<=radius;j++) {
            int half=radius-Math.abs(j); rect(x-half,y+j,x+half+1,y+j+1,color);
        }
    }
    private static String lang(String k,Object... args) { return I18n.func_135052_a("blockbuster.timeline.editor."+k,args); }
    private static void text(FontRenderer f,String s,int x,int y,int width,int color) {
        if (width<5 || s==null) return;
        if (f.func_78256_a(s)>width) {
            String dots="...";
            s=width>f.func_78256_a(dots)+6 ? f.func_78269_a(s,width-f.func_78256_a(dots))+dots : f.func_78269_a(s,width);
        }
        f.func_175063_a(s,x,y,color);
    }
    private static void rect(int x,int y,int r,int b,int color) { if (r>x && b>y) Gui.func_73734_a(x,y,r,b,color); }
    private TimelineEditor() {}
}
