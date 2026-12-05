package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

import java.util.*;
import mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.GuiRecordTimeline;
import mchorse.blockbuster.recording.actions.Action;
import mchorse.blockbuster.recording.actions.MorphAction;
import mchorse.blockbuster.recording.data.Record;
import mchorse.mclib.client.gui.framework.GuiBase;
import mchorse.mclib.client.gui.framework.elements.buttons.GuiIconElement;
import mchorse.mclib.client.gui.framework.elements.context.GuiSimpleContextMenu;
import mchorse.mclib.client.gui.framework.elements.utils.GuiContext;
import mchorse.mclib.client.gui.utils.Icons;
import mchorse.mclib.client.gui.utils.keys.IKey;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Gui;
import net.minecraft.client.gui.GuiScreen;
import net.minecraft.client.resources.I18n;
import org.lwjgl.input.Keyboard;
import org.lwjgl.input.Mouse;

public final class AnimatorTools {
    private static final Map<GuiAnimatorPanel,AnimatorTools> states=new WeakHashMap<>();
    private Record record, markRecord;
    private String markLimb, notice="";
    private int mark=-1;
    private long until;
    private LimbClip clip;
    private PoseHistory history=new PoseHistory();
    private final SortedSet<Integer> starts=new TreeSet<>(), arrivals=new TreeSet<>();
    private boolean stale=true;

    private static AnimatorTools state(GuiAnimatorPanel p) {
        AnimatorTools s=states.computeIfAbsent(p,k->new AnimatorTools());
        if(s.record!=p.record) {
            s.record=p.record; s.history=new PoseHistory(); s.stale=true; s.markRecord=null; s.mark=-1;
            s.notice="";
        }
        return s;
    }
    private static String tr(String key,Object... args) {
        return I18n.func_135052_a("blockbuster.animtools."+key,args);
    }
    public static void install(GuiAnimatorPanel p) {
        Minecraft mc=Minecraft.func_71410_x();
        GuiIconElement more=new GuiIconElement(mc,Icons.MORE,b -> {
            GuiContext c=GuiBase.getCurrent();
            if(c!=null)c.setContextMenu(menu(p,mc));
        });
        more.tooltip(IKey.lang("blockbuster.animtools.tools"));
        more.flex().relative(p.tools).set(109,0,20,20);
        p.tools.add(more);
    }
    private static GuiSimpleContextMenu menu(GuiAnimatorPanel p,Minecraft mc) {
        AnimatorTools s=state(p);
        GuiSimpleContextMenu m=new GuiSimpleContextMenu(mc);
        m.action(IKey.str(tr("undo")),()->travel(p,false));
        m.action(IKey.str(tr("redo")),()->travel(p,true));
        m.action(IKey.str(tr("mark")),()->s.layer(p,0));
        m.action(IKey.str(tr("copy")+(s.markRecord==p.record && s.mark>=0?" ["+s.mark+"]":"")),()->s.layer(p,1));
        m.action(IKey.str(tr("apply")+(s.clip==null?"":" ["+s.clip.limb+", "+s.clip.values.length+"t]")),()->s.layer(p,2));
        return m;
    }
    private void say(String key,Object... args) {
        notice=tr(key,args);until=System.currentTimeMillis()+4500;
    }
    private static void invalidate(GuiAnimatorPanel p,int tick) {
        p.key=null;p.tick=-1;p.listed=null;p.rebuild=true;p.dirty=false;
        p.panel.timeline.refresh();p.panel.timeline.setCursor(tick);state(p).stale=true;
    }
    private void layer(GuiAnimatorPanel p,int command) {
        if(p.record==null || p.record!=p.panel.record || p.isPlaying())return;
        int t=p.panel.timeline.getCurrentTick();
        if(t<0 || t>=record.actions.size()) {say("cursor");return;}
        String limb=p.limb;
        if(limb==null || p.selectedPart()>=0) {say("select");return;}
        if(command==0) {
            markRecord=record;mark=t;markLimb=limb;say("marked",limb,t);return;
        }
        p.flush();finish(p);
        try {
            if(command==1) {
                if(markRecord!=record || mark<0) {say("first");return;}
                clip=LimbClip.copy(record,p.getBaseMorph(),p.entity(),markLimb,mark,t);
                say("copied",clip.limb,clip.values.length);return;
            }
            if(clip==null){say("first");return;}
            List<MorphAction> plan=clip.plan(record,p.getBaseMorph(),p.entity(),limb,t);
            history.begin(record,t);LimbClip.apply(record,t,plan,PoseHistory.SERVER);
            history.finish(record);invalidate(p,t);say("applied",limb,clip.values.length);
        } catch(IllegalArgumentException e) {
            String reason=e.getMessage();
            if(!Arrays.asList("range","room","tail","missing").contains(reason))throw e;
            say(reason);
        }
    }
    public static void beforeEdit(GuiAnimatorPanel p) {
        if(p.record!=null && p.record==p.panel.record && !p.isPlaying()) {
            state(p).history.begin(p.record,p.panel.timeline.getCurrentTick());
            state(p).stale=true;
        }
    }
    public static void finish(GuiAnimatorPanel p) {
        if(p.record!=null)state(p).history.finish(p.record);
    }
    private static void travel(GuiAnimatorPanel p,boolean forward) {
        if(p.record==null || p.record!=p.panel.record)return;
        AnimatorTools s=state(p);p.stop();p.flush();
        int tick=s.history.step(p.record,forward,PoseHistory.SERVER);
        if(tick>=0)invalidate(p,tick);
        s.say(tick==-2?"stale":tick<0?"empty":forward?"redone":"undone");
    }
    public static boolean shortcut(GuiAnimatorPanel p,GuiContext c) {
        if(!p.isVisible() || c.isFocused() || c.hasContextMenu() || !GuiScreen.func_146271_m())return false;
        boolean z=c.keyCode==Keyboard.KEY_Z, y=c.keyCode==Keyboard.KEY_Y;
        if(!z && !y)return false;
        if(!Keyboard.isRepeatEvent())travel(p,y || GuiScreen.func_146272_n());
        return true;
    }
    public static void afterDraw(GuiAnimatorPanel p,GuiContext c) {
        AnimatorTools s=state(p);
        if(s.history.pending!=null && !(Mouse.isButtonDown(0)||Mouse.isButtonDown(1)||Mouse.isButtonDown(2)))finish(p);
        if(s.notice.isEmpty() || System.currentTimeMillis()>s.until || p.record==null)return;
        int width=Math.min(p.area.w-16,c.font.func_78256_a(s.notice)+10);
        if(width<24)return;
        List<String> lines=c.font.func_78271_c(s.notice,width-8);
        int x=p.area.mx()-width/2,y=p.controls.area.y-lines.size()*10-8;
        Gui.func_73734_a(x,y,x+width,y+lines.size()*10+4,0xe51a2028);
        for(String line:lines) {c.font.func_175063_a(line,x+4,y+2,0xffffff);y+=10;}
    }
    public static void refresh(GuiRecordTimeline t) {
        if(t.panel!=null && t.panel.animator!=null)state(t.panel.animator).stale=true;
    }
    public static void ruler(GuiRecordTimeline t,GuiContext c) {
        GuiAnimatorPanel p=t.panel.animator;
        if(p==null || !p.isVisible() || p.record==null || p.record!=t.panel.record)return;
        AnimatorTools s=state(p);
        if(s.stale) {
            s.starts.clear();s.arrivals.clear();
            for(int i=0;i<p.record.actions.size();i++) {
                List<Action> row=p.record.actions.get(i);
                if(row!=null)for(Action a:row)if(a instanceof MorphAction) {
                    int dest=PoseKeyframes.arrival(i,(MorphAction)a);
                    s.starts.add(i);if(dest<p.record.actions.size())s.arrivals.add(dest);
                }
            }
            s.stale=false;
        }
        int w=t.scroll.scrollItemSize;if(w<=0)return;
        int left=t.area.x,right=t.area.ex(),x0=t.scroll.x-t.scroll.scroll;
        int first=Math.max(0,(left-x0)/w),last=Math.min(p.record.actions.size(),(right-x0)/w+1);
        if(last<=first)return;
        int y=t.area.y-5;
        Gui.func_73734_a(left,y,right,y+5,0xff222831);
        for(int i:s.starts.subSet(first,last)) {
            int x=x0+i*w;Gui.func_73734_a(Math.max(left,x),y,Math.min(right,x+w),y+2,0xff63afef);
        }
        for(int i:s.arrivals.subSet(first,last)) {
            int x=x0+i*w+w/2;if(x>=left && x<right)Gui.func_73734_a(x-1,y+1,x+2,y+5,0xffffc457);
        }
        int cursor=t.getCurrentTick(),x=x0+cursor*w;
        if(cursor>=0 && x>=left && x<right) {
            Gui.func_73734_a(x,y,x+2,t.area.ey()-13,0xff73f1d5);
            Gui.func_73734_a(x,y,Math.min(right,x+5),y+3,0xff73f1d5);
        }
        if(c.mouseX>=left && c.mouseX<right && c.mouseY>=y && c.mouseY<y+6) {
            String hint=tr("legend");
            int tx=Math.max(left,Math.min(c.mouseX,right-c.font.func_78256_a(hint)-6));
            Gui.func_73734_a(tx,y-13,right,y,0xf0222831);
            c.font.func_175063_a(hint,tx+3,y-11,0xffffff);
        }
    }
}
