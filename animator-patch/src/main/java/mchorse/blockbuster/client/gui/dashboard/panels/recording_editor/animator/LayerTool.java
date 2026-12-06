package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

import mchorse.blockbuster.api.ModelPose;
import mchorse.blockbuster.api.ModelTransform;
import mchorse.blockbuster.network.server.recording.actions.ServerHandlerActionsChange;
import mchorse.blockbuster.recording.actions.Action;
import mchorse.blockbuster.recording.actions.MorphAction;
import mchorse.blockbuster.recording.data.Record;
import mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.GuiRecordingEditorPanel;
import mchorse.blockbuster_pack.morphs.CustomMorph;
import mchorse.mclib.client.gui.framework.elements.input.GuiBaseTextElement;
import mchorse.mclib.client.gui.framework.elements.utils.GuiContext;
import mchorse.metamorph.api.MorphUtils;
import mchorse.metamorph.api.morphs.AbstractMorph;
import net.minecraft.client.Minecraft;
import net.minecraft.entity.EntityLivingBase;
import net.minecraft.util.text.TextComponentTranslation;
import org.lwjgl.input.Keyboard;

/** Three-marker workflow for baking a single-limb layer into compatible MorphActions. */
public final class LayerTool {
    private static final Map<GuiAnimatorPanel, Session> SESSIONS = new WeakHashMap<GuiAnimatorPanel, Session>();
    private static final Map<GuiAnimatorPanel, Boolean> SHOWN = new WeakHashMap<GuiAnimatorPanel, Boolean>();

    private LayerTool() {}

    public static void onShow(GuiAnimatorPanel panel) {
        if (panel != null && !SHOWN.containsKey(panel)) {
            SHOWN.put(panel, Boolean.TRUE);
            message("blockbuster.layers.help");
        }
    }

    public static boolean handleKeyTyped(GuiAnimatorPanel panel, GuiContext context, String limb, int tick) {
        if (panel == null || context == null || panel.isPlaying() || context.activeElement instanceof GuiBaseTextElement) {
            return false;
        }

        Session session = SESSIONS.get(panel);
        if (context.keyCode == Keyboard.KEY_ESCAPE && session != null) {
            SESSIONS.remove(panel);
            message("blockbuster.layers.cancelled");
            return true;
        }

        boolean control = Keyboard.isKeyDown(Keyboard.KEY_LCONTROL) || Keyboard.isKeyDown(Keyboard.KEY_RCONTROL);
        boolean shift = Keyboard.isKeyDown(Keyboard.KEY_LSHIFT) || Keyboard.isKeyDown(Keyboard.KEY_RSHIFT);
        if (context.keyCode != Keyboard.KEY_L || !control || !shift) {
            return false;
        }

        GuiRecordingEditorPanel editor = panel.panel;
        Record record = editor == null ? null : editor.record;
        if (record == null || tick < 0 || tick >= record.actions.size()) {
            message("blockbuster.layers.invalid_record");
            return true;
        }

        if (session == null) {
            if (limb == null || limb.isEmpty()) {
                message("blockbuster.layers.select_limb");
                return true;
            }
            Session next = new Session(record, tick, limb);
            SESSIONS.put(panel, next);
            message("blockbuster.layers.source_start", tick, limb);
            return true;
        }

        if (session.source == null) {
            captureSource(panel, session, record, tick);
            return true;
        }

        bake(panel, session, record, tick);
        return true;
    }

    private static void captureSource(GuiAnimatorPanel panel, Session session, Record record, int tick) {
        if (record != session.sourceRecord) {
            SESSIONS.remove(panel);
            message("blockbuster.layers.return_to_source");
            return;
        }

        final LayerRange range;
        try {
            range = LayerRange.inclusive(session.sourceStart, tick);
        } catch (IllegalArgumentException e) {
            SESSIONS.remove(panel);
            message("blockbuster.layers.invalid_range");
            return;
        }
        if (range.end >= record.actions.size()) {
            SESSIONS.remove(panel);
            message("blockbuster.layers.invalid_range");
            return;
        }

        EntityLivingBase entity = panel.preview == null ? null : panel.preview.entity();
        if (entity == null) {
            SESSIONS.remove(panel);
            message("blockbuster.layers.no_preview");
            return;
        }

        List<ModelTransform> transforms = new ArrayList<ModelTransform>(range.length());
        String model = null;
        try {
            for (int offset = 0; offset < range.length(); offset++) {
                AbstractMorph resolved = PoseKeyframes.resolve(record, null, range.sourceTick(offset)).morph;
                if (!(resolved instanceof CustomMorph)) {
                    throw new IllegalStateException("source morph is not a custom model");
                }
                CustomMorph morph = (CustomMorph) resolved;
                if (morph.model == null) morph.updateModel();
                if (morph.model == null) throw new IllegalStateException("source model is unavailable");
                String currentModel = morph.getKey();
                if (model == null) model = currentModel;
                if (!model.equals(currentModel)) throw new IllegalStateException("source model changes in range");

                ModelPose pose = PoseKeyframes.currentPose(morph, entity);
                ModelTransform transform = pose == null ? null : pose.limbs.get(session.limb);
                if (transform == null) throw new IllegalStateException("source limb is unavailable");
                ModelPose oneLimb = new ModelPose();
                oneLimb.limbs.put(session.limb, transform.clone());
                transforms.add(oneLimb.limbs.get(session.limb));
            }
        } catch (RuntimeException e) {
            SESSIONS.remove(panel);
            message("blockbuster.layers.source_unsupported");
            return;
        }

        session.sourceRange = range;
        session.sourceModel = model;
        session.source = transforms;
        message("blockbuster.layers.source_ready", range.length(), session.limb, record.filename);
    }

    private static void bake(GuiAnimatorPanel panel, Session session, Record record, int destinationStart) {
        LayerRange range = session.sourceRange;
        if (range == null || session.source == null || !range.fitsAt(destinationStart, record.actions.size())) {
            message("blockbuster.layers.destination_too_short", range == null ? 0 : range.length());
            return;
        }

        EntityLivingBase entity = panel.preview == null ? null : panel.preview.entity();
        if (entity == null) {
            message("blockbuster.layers.no_preview");
            return;
        }

        List<List<Action>> actions = new ArrayList<List<Action>>(range.length() + 1);
        try {
            for (int offset = 0; offset < range.length(); offset++) {
                int targetTick = range.destinationTick(destinationStart, offset);
                AbstractMorph resolved = PoseKeyframes.resolve(record, null, targetTick).morph;
                if (!(resolved instanceof CustomMorph)) throw new IllegalStateException("target morph is not a custom model");
                CustomMorph base = (CustomMorph) resolved;
                if (base.model == null) base.updateModel();
                if (base.model == null || !session.sourceModel.equals(base.getKey())) {
                    throw new IllegalStateException("target model is incompatible");
                }

                ModelPose basePose = PoseKeyframes.currentPose(base, entity);
                ModelPose merged = LayerPose.overlayLimb(basePose, singleLimb(session), session.limb);
                if (merged == null) throw new IllegalStateException("target limb is unavailable");

                CustomMorph baked = (CustomMorph) MorphUtils.copy(base);
                baked.customPose = baked.convertProp(merged);
                baked.animation.animates = false;
                baked.animation.duration = 0;
                baked.animation.progress = 0;
                baked.animation.paused = false;
                actions.add(Collections.<Action>singletonList(new MorphAction(baked)));
            }

            int restoreTick = range.restoreTick(destinationStart, record.actions.size());
            if (restoreTick >= 0) {
                AbstractMorph restore = PoseKeyframes.resolve(record, null, restoreTick).morph;
                if (!(restore instanceof CustomMorph) || !session.sourceModel.equals(((CustomMorph) restore).getKey())) {
                    throw new IllegalStateException("base pose cannot be restored");
                }
                actions.add(Collections.<Action>singletonList(new MorphAction(MorphUtils.copy(restore))));
            }
        } catch (RuntimeException e) {
            message("blockbuster.layers.destination_unsupported");
            return;
        }

        UndoHistory.before(panel, "layer");
        try {
            ServerHandlerActionsChange.addActions(actions, record, destinationStart);
            UndoHistory.finish(panel);
            editorRefresh(panel, destinationStart);
            message("blockbuster.layers.applied", session.limb, destinationStart, destinationStart + range.length() - 1);
            SESSIONS.remove(panel);
        } catch (RuntimeException e) {
            UndoHistory.finish(panel);
            message("blockbuster.layers.write_failed");
        }
    }

    private static ModelPose singleLimb(Session session) {
        ModelPose pose = new ModelPose();
        pose.limbs.put(session.limb, session.source.get(session.nextSourceOffset++));
        return pose;
    }

    private static void editorRefresh(GuiAnimatorPanel panel, int destinationStart) {
        panel.panel.timeline.refresh();
        panel.panel.jumpTo(destinationStart);
    }

    private static void message(String key, Object... args) {
        Minecraft mc = Minecraft.func_71410_x();
        if (mc.field_71439_g != null) {
            mc.field_71439_g.func_145747_a(new TextComponentTranslation(key, args));
        }
    }

    private static final class Session {
        private final Record sourceRecord;
        private final int sourceStart;
        private final String limb;
        private LayerRange sourceRange;
        private String sourceModel;
        private List<ModelTransform> source;
        private int nextSourceOffset;

        private Session(Record sourceRecord, int sourceStart, String limb) {
            this.sourceRecord = sourceRecord;
            this.sourceStart = sourceStart;
            this.limb = limb;
        }
    }
}
