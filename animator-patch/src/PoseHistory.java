package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

import java.util.*;
import mchorse.blockbuster.network.server.recording.actions.ServerHandlerActionsChange;
import mchorse.blockbuster.recording.actions.Action;
import mchorse.blockbuster.recording.actions.MorphAction;
import mchorse.blockbuster.recording.data.Record;
import net.minecraft.nbt.NBTTagCompound;

/** Indexes matter: a tick may contain a pose before, between, or after other actions. */
final class PoseHistory {
    static final class Image extends TreeMap<Integer, SortedMap<Integer,NBTTagCompound>> {
        Image(Record rec) {
            for (int t=0;t<rec.actions.size();t++) {
                List<Action> actions=rec.actions.get(t);
                if (actions==null) continue;
                for (int i=0;i<actions.size();i++) if (actions.get(i) instanceof MorphAction) {
                    NBTTagCompound tag=new NBTTagCompound();
                    actions.get(i).toNBT(tag);
                    computeIfAbsent(t, k -> new TreeMap<>()).put(i,tag);
                }
            }
        }
    }
    static final class Edit {
        final Image before, after;
        final int tick;
        Edit(Image a, Image b,int t) {
            Set<Integer> common=new HashSet<>(a.keySet());
            for (int k:common) if (Objects.equals(a.get(k), b.get(k))) {a.remove(k); b.remove(k);}
            before=a; after=b; tick=t;
        }
        Set<Integer> ticks() {
            Set<Integer> all=new TreeSet<>(before.keySet()); all.addAll(after.keySet()); return all;
        }
    }
    interface Writer {
        void remove(Record r,int t,List<Action> actions);
        void add(Record r,int t,int index,MorphAction action);
        void edit(Record r,int t,int index,MorphAction action);
    }
    static final Writer SERVER=new Writer() {
        public void remove(Record r,int t,List<Action> a) {
            ServerHandlerActionsChange.deleteActions(r,t,r.getActionsMask(t,Collections.singletonList(a)));
        }
        public void add(Record r,int t,int i,MorphAction a) { ServerHandlerActionsChange.addAction(a,r,t,i); }
        public void edit(Record r,int t,int i,MorphAction a) { ServerHandlerActionsChange.editAction(a,r,t,i); }
    };
    final Deque<Edit> undo=new ArrayDeque<>(), redo=new ArrayDeque<>();
    Image pending;
    int cursor;
    void begin(Record r,int t) { if(pending==null) {pending=new Image(r);cursor=t;} }
    void finish(Record r) {
        if(pending==null)return;
        Edit change=new Edit(pending,new Image(r),cursor); pending=null;
        if(change.before.isEmpty() && change.after.isEmpty())return;
        undo.push(change);if(undo.size()>32)undo.removeLast();redo.clear();
    }
    static MorphAction decode(NBTTagCompound tag) {
        MorphAction a=new MorphAction();a.fromNBT(tag.func_74737_b());return a;
    }
    static void restore(Record r,int tick,SortedMap<Integer,NBTTagCompound> from,SortedMap<Integer,NBTTagCompound> to,Writer w) {
        if(from==null)from=Collections.emptySortedMap();
        if(to==null)to=Collections.emptySortedMap();
        if(from.keySet().equals(to.keySet())) {
            for(int i:to.keySet()) if(!from.get(i).equals(to.get(i))) w.edit(r,tick,i,decode(to.get(i)));
        } else {
            List<Action> remove=new ArrayList<>();
            for(int i:from.keySet())remove.add(r.actions.get(tick).get(i));
            if(!remove.isEmpty())w.remove(r,tick,remove);
            for(int i:to.keySet())w.add(r,tick,i,decode(to.get(i)));
        }
    }
    // Reject stale history instead of overwriting a newer edit to the same pose.
    int step(Record r,boolean forward,Writer w) {
        finish(r);
        Deque<Edit> src=forward?redo:undo, dst=forward?undo:redo;
        if(src.isEmpty())return -1;
        Edit e=src.peek();Image from=forward?e.before:e.after, to=forward?e.after:e.before;
        Image now=new Image(r); Set<Integer> ticks=e.ticks();
        for(int t:ticks) if(t>=r.actions.size() || !Objects.equals(now.get(t),from.get(t))) {
            undo.clear();redo.clear();return -2;
        }
        for(int t:ticks)restore(r,t,from.get(t),to.get(t),w);
        dst.push(src.pop());return e.tick;
    }
}
