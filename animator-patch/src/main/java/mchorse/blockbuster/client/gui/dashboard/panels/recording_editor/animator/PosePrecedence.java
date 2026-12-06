package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

import java.util.ArrayDeque;
import mchorse.blockbuster.recording.actions.MorphAction;
import mchorse.blockbuster.recording.data.Record;
import mchorse.metamorph.api.MorphUtils;
import mchorse.metamorph.api.morphs.AbstractMorph;
import mchorse.metamorph.api.morphs.utils.Animation;

public final class PosePrecedence {
    private static final class Start {
        final int tick;
        final MorphAction action;
        Start(Record.FoundAction found) { tick=found.tick; action=found.action; }
    }

    private static AbstractMorph copy(AbstractMorph m) {
        return m==null ? null : PoseKeyframes.converter.apply(MorphUtils.copy(m));
    }

    // seekMorphAction reuses its result object. Copy each start before seeking again.
    static AbstractMorph sample(Record record, AbstractMorph base, int tick, MorphAction active, int start) {
        if (active==null) {
            AbstractMorph m=copy(base);
            MorphUtils.pause(m,null,tick);
            return m;
        }
        ArrayDeque<Start> chain=new ArrayDeque<>();
        int boundary=start;
        Record.FoundAction found=record.seekMorphAction(start,active);
        while (found!=null) {
            Start previous=new Start(found);
            chain.addFirst(previous);
            Animation animation=Posers.animation(previous.action.morph);
            if (animation==null || !animation.ignored && (!animation.animates || animation.duration<=boundary-previous.tick)) break;
            boundary=previous.tick;
            found=record.seekMorphAction(previous.tick,previous.action);
        }
        AbstractMorph evaluated=copy(base);
        MorphUtils.pause(evaluated,null,chain.isEmpty() ? start : chain.peekFirst().tick);
        while (!chain.isEmpty()) {
            Start prev=chain.removeFirst();
            int next=chain.isEmpty() ? start : chain.peekFirst().tick;
            AbstractMorph m=copy(prev.action.morph);
            MorphUtils.pause(m,evaluated,next-prev.tick);
            evaluated=m;
        }
        AbstractMorph m=copy(active.morph);
        MorphUtils.pause(m,evaluated,tick-start);
        return m;
    }

    public static PoseKeyframes.Resolved resolve(Record record, AbstractMorph base, int tick) {
        PoseKeyframes.Resolved result=new PoseKeyframes.Resolved();
        tick=PoseKeyframes.clampTick(record,tick);
        if (tick<0) return result;
        Record.FoundAction found=record.seekMorphAction(tick,null);
        if (found!=null) { result.action=found.action; result.tick=found.tick; }
        result.morph=sample(record,base,tick,result.action,result.tick);
        return result;
    }

    // The slider moves the start backwards from a fixed arrival. Crossing an earlier
    // morph would reverse their replay order and let the old pose overwrite this one.
    public static int safeDuration(Record record, PoseKeyframes.Key key, int arrival, int requested) {
        Record.FoundAction prev=record.seekMorphAction(key.tick,key.action);
        int earliest=prev==null ? 0 : prev.tick;
        return Math.min(Math.max(0, requested),Math.max(0,arrival-earliest));
    }

    // In the raw action editor, the handle instead extends forward from a fixed start.
    public static void boundHandle(MorphAction action, Record record, int start, int index) {
        if (action==null || !Posers.canPose(action.morph)) return;
        Animation a=Posers.animation(action.morph);
        if (a==null || !a.animates) return;
        int last=(int)Math.min(record.actions.size()-1L,(long)start+a.duration);
        for(int tick=start+1;tick<=last;tick++) {
            java.util.List<mchorse.blockbuster.recording.actions.Action> frame=record.actions.get(tick);
            if(frame==null) continue;
            for(mchorse.blockbuster.recording.actions.Action next:frame) if(next instanceof MorphAction) {
                a.duration=tick-start;
                return;
            }
        }
    }

    public static void writeHandle(mchorse.blockbuster.recording.actions.Action action, Record record, int start, int index) {
        if(action instanceof MorphAction) boundHandle((MorphAction)action,record,start,index);
        mchorse.blockbuster.network.server.recording.actions.ServerHandlerActionsChange.editAction(action,record,start,index);
    }

    public static void ownsPose(GuiAnimatorPanel p) {
        PoseKeyframes.Key key=p.key;
        if(key!=null && key.animation()!=null) key.animation().ignored=false;
    }
    private PosePrecedence() {}
}
