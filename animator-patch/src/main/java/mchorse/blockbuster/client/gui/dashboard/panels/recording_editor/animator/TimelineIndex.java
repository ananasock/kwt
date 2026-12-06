package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

import java.util.*;
import mchorse.blockbuster.recording.actions.Action;
import mchorse.blockbuster.recording.actions.ActionRegistry;
import net.minecraft.client.resources.I18n;
import mchorse.blockbuster.recording.actions.MorphAction;
import mchorse.blockbuster.recording.data.Record;

final class TimelineIndex {
    final NavigableMap<Integer, PoseKeyframes.Key> keys = new TreeMap<>();
    final NavigableMap<Integer, Integer> blends = new TreeMap<>();
    final NavigableSet<Integer> events = new TreeSet<>();
    private final NavigableSet<Integer> starts = new TreeSet<>();

    TimelineIndex(Record record) {
        TreeSet<Integer> candidates = new TreeSet<>();
        for (int t=0; t<record.actions.size(); t++) {
            List<Action> frame = record.actions.get(t);
            if (frame == null) continue;
            for (Action action : frame) {
                if (!(action instanceof MorphAction)) { events.add(t); continue; }
                starts.add(t);
                MorphAction morph = (MorphAction)action;
                if (morph.morph == null || !Posers.canPose(morph.morph)) {
                    events.add(t);
                    blends.remove(t);
                    continue;
                }
                int duration = PoseKeyframes.duration(morph);
                long arrival = (long)t + duration;
                if (arrival < record.actions.size()) candidates.add((int)arrival);
                if (duration > 0) blends.put(t, (int)Math.min(arrival, record.actions.size()-1L));
                else blends.remove(t);
            }
        }
        for (Map.Entry<Integer,Integer> b : blends.entrySet()) {
            Integer next = starts.higher(b.getKey());
            if (next != null && next < b.getValue()) b.setValue(next);
        }
        for (int t : candidates) {
            PoseKeyframes.Key k = PoseKeyframes.findKey(record,t);
            if (k != null) keys.put(t,k);
        }
    }

    String eventNames(int tick,Record record) {
        Set<String> names=new LinkedHashSet<>();
        List<Action> frame=record.actions.get(tick);
        if (frame==null) return "";
        for (Action a:frame) {
            if (a instanceof MorphAction && ((MorphAction)a).morph!=null && Posers.canPose(((MorphAction)a).morph)) continue;
            String id=ActionRegistry.NAME_TO_CLASS.inverse().get(a.getClass());
            if (id==null) { names.add(a.getClass().getSimpleName()); continue; }
            String key="blockbuster.gui.record_editor.actions."+id+".title";
            String title=I18n.func_135052_a(key);
            names.add(title.equals(key) ? id : title);
        }
        return String.join(", ",names);
    }

    // Moving a key slides its existing transition; don't overwrite or cross a different morph.
    int limitMove(int from, int to, int count) {
        PoseKeyframes.Key key = keys.get(from);
        if (key == null) return from;
        int span = from - key.tick;
        Integer prev = starts.lower(key.tick), next = starts.higher(key.tick);
        int lo = prev == null ? span : prev+1+span;
        if (prev != null && blends.containsKey(prev)) lo = Math.max(lo, blends.get(prev) + span);
        int hi = next == null ? count-1 : next-1;
        return lo > hi ? from : (int)TimelineMetrics.clamp(to, Math.min(lo,from), Math.max(hi,from));
    }
}
