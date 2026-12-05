package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

import java.util.*;
import mchorse.blockbuster.recording.actions.Action;
import mchorse.blockbuster.recording.actions.MorphAction;
import mchorse.blockbuster.recording.data.Record;
import mchorse.metamorph.api.morphs.AbstractMorph;
import mchorse.metamorph.api.morphs.utils.Animation;
import net.minecraft.entity.EntityLivingBase;

final class LimbClip {
    static final int LIMIT=200;
    final String limb;
    final double[][] values;
    LimbClip(String limb,double[][] values) {this.limb=limb;this.values=values;}
    static IPoser poser(AbstractMorph m,String limb) {
        IPoser p=Posers.of(m);
        if(p==null || !p.limbs(m).contains(limb))throw new IllegalArgumentException("missing");
        return p;
    }
    static LimbClip copy(Record r, AbstractMorph base,EntityLivingBase entity,String limb,int a,int b) {
        int start=Math.min(a,b), len=Math.abs(b-a)+1;
        if(start<0 || Math.max(a,b)>=r.actions.size() || len>LIMIT)throw new IllegalArgumentException("range");
        double[][] values=new double[len][];
        for(int i=0;i<len;i++) {
            AbstractMorph m=PoseKeyframes.resolve(r,base,start+i).morph;
            IPoser p=poser(m,limb);
            IPoser.Limb bone=p.limb(m,limb,entity,false);
            if(bone==null)throw new IllegalArgumentException("missing");
            values[i]=bone.get().clone();
        }
        return new LimbClip(limb,values);
    }
    // Plan against the untouched recording: sampling a partially baked record feeds overrides back into the base.
    List<MorphAction> plan(Record r,AbstractMorph base,EntityLivingBase entity,String target,int start) {
        int end=start+values.length-1;
        if(start<0 || end>=r.actions.size())throw new IllegalArgumentException("room");
        int last=end;
        if(end+1<r.actions.size()) {
            last=end+1;
            PoseKeyframes.Resolved at=PoseKeyframes.resolve(r,base,last);
            if(at.action!=null) {
                int arrival=Math.min(r.actions.size()-1,PoseKeyframes.arrival(at.tick,at.action));
                while(last<arrival && lastMorph(r,last+1)<0)last++;
            }
            // A new non-pose morph replaces the overlay on its own.
            if(lastMorph(r,end+1)>=0 && Posers.of(at.morph)==null)last=end;
        }
        if(last-start+1>LIMIT*2)throw new IllegalArgumentException("tail");
        List<MorphAction> output=new ArrayList<>();
        for(int t=start;t<=last;t++) {
            PoseKeyframes.Resolved at=PoseKeyframes.resolve(r,base,t);
            IPoser p=t<=end?poser(at.morph,target):Posers.of(at.morph);
            if(p==null)throw new IllegalArgumentException("missing");
            // Resolve works on converted copies (including supported vanilla-to-custom conversions).
            AbstractMorph frozen=p.freeze(at.morph,at.morph,entity);
            if(frozen==null || !p.ensurePose(frozen,entity))throw new IllegalArgumentException("missing");
            Animation anim=Posers.animation(frozen);
            if(anim==null)throw new IllegalArgumentException("missing");
            anim.reset(); anim.animates=false; anim.ignored=false;
            if(t<=end) {
                IPoser.Limb dest=p.limb(frozen,target,entity,true);
                if(dest==null)throw new IllegalArgumentException("missing");
                dest.set(values[t-start]);
            }
            output.add(new MorphAction(frozen));
        }
        return output;
    }
    static int lastMorph(Record r,int tick) {
        List<Action> row=r.actions.get(tick);
        if(row!=null)for(int i=row.size()-1;i>=0;i--)if(row.get(i) instanceof MorphAction)return i;
        return -1;
    }
    static void apply(Record r,int start,List<MorphAction> poses,PoseHistory.Writer w) {
        for(int i=0;i<poses.size();i++) {
            int t=start+i, idx=lastMorph(r,t);
            if(idx<0)w.add(r,t,-1,poses.get(i));else w.edit(r,t,idx,poses.get(i));
        }
    }
}
