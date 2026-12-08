package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

import java.lang.reflect.Field;
import java.util.*;
import mchorse.blockbuster.recording.actions.Action;
import mchorse.blockbuster.recording.actions.MorphAction;
import mchorse.blockbuster.recording.data.Record;

public class PosePrecedenceTest {
    public static void main(String[] args) throws Exception {
        Class<?> unsafe=Class.forName("sun.misc.Unsafe");
        Field instance=unsafe.getDeclaredField("theUnsafe");
        instance.setAccessible(true);
        Record r=(Record)unsafe.getMethod("allocateInstance",Class.class).invoke(instance.get(null),Record.class);
        r.actions=new ArrayList<List<Action>>(Collections.nCopies(70,null));
        MorphAction first=new MorphAction(), second=new MorphAction();
        r.addAction(8,first);
        r.addAction(32,second);
        PoseKeyframes.Key key=new PoseKeyframes.Key(32,0,second);
        if(PosePrecedence.safeDuration(r,key,56,55)!=48) throw new AssertionError("Later action crossed its predecessor");
        if(PosePrecedence.safeDuration(r,key,56,16)!=16) throw new AssertionError("Non-overlapping edit changed");
        if(PosePrecedence.safeDuration(r,key,56,-9)!=0) throw new AssertionError("Negative duration");
        if(PosePrecedence.safeDuration(r,new PoseKeyframes.Key(8,0,first),56,99)!=56)
            throw new AssertionError("First key cannot move past tick zero");
    }
}
