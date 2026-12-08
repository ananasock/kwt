import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

public class TimelineEditorTest {
    private static final String PKG="mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.";
    public static void main(String[] args) throws Exception {
        Class<?> canvas=Class.forName(PKG+"animator.TimelineEditor"), timeline=Class.forName(PKG+"GuiRecordTimeline");
        Class<?> context=Class.forName("mchorse.mclib.client.gui.framework.elements.utils.GuiContext");
        for (String method:new String[]{"draw","mouseClicked","mouseReleased","mouseScrolled","keyTyped"}) {
            canvas.getMethod(method,timeline,context);
        }
        for (String locale:new String[]{"en_US","ru_RU"}) {
            Properties labels=new Properties();
            try(InputStream s=canvas.getClassLoader().getResourceAsStream("assets/blockbuster/lang/"+locale+".lang")) {
                labels.load(new InputStreamReader(s,StandardCharsets.UTF_8));
            }
            for (String k:new String[]{"title","time","keys","poses","blends","transitions","events","tick","fit","empty"}) {
                if(labels.getProperty("blockbuster.timeline.editor."+k,"").trim().isEmpty())throw new AssertionError(locale+":"+k);
            }
            for(String k:new String[]{"hint","hint_short","hover_key","mark_end","place","play_hint","pan_hint","fit_hint"}) {
                if(labels.containsKey("blockbuster.timeline.editor."+k)) throw new AssertionError("Unexpected menu hint: "+k);
            }
            if(labels.containsKey("blockbuster.layers.help")) throw new AssertionError("Unexpected welcome hint");
        }
    }
}
