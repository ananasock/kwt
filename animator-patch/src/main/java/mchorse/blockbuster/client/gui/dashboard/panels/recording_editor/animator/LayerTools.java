package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

import java.lang.reflect.Field;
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
import mchorse.blockbuster.recording.data.Record.FoundAction;
import mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.GuiRecordingEditorPanel;
import mchorse.blockbuster_pack.morphs.CustomMorph;
import mchorse.mclib.client.gui.framework.elements.input.GuiBaseTextElement;
import mchorse.mclib.client.gui.framework.elements.utils.GuiContext;
import mchorse.metamorph.api.MorphUtils;
import mchorse.metamorph.api.morphs.AbstractMorph;
import net.minecraft.client.Minecraft;
import net.minecraft.entity.EntityLivingBase;
import net.minecraft.client.resources.I18n;
import net.minecraft.util.text.TextComponentString;
import org.lwjgl.input.Keyboard;

/** Three-marker workflow for baking a single-limb layer into compatible MorphActions. */
public final class LayerTools {
    private static final Map<GuiAnimatorPanel, Session> SESSIONS = new WeakHashMap<GuiAnimatorPanel, Session>();
    private static final Map<GuiAnimatorPanel, Boolean> SHOWN = new WeakHashMap<GuiAnimatorPanel, Boolean>();
    private static final Field LIMB = field("limb");
    private static final Field TICK = field("tick");

    private LayerTools() {}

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

        advanceAt(panel, limb, tick);
        return true;
    }

    public static int stage(GuiAnimatorPanel panel) {
        Session session = SESSIONS.get(panel);
        return session == null ? 0 : session.source == null ? 1 : 2;
    }

    static int clipStart(GuiAnimatorPanel panel, Record record, int cursor) {
        Session s = SESSIONS.get(panel);
        if (s == null) return -1;
        return s.source != null ? cursor : s.sourceRecord == record ? s.sourceStart : -1;
    }

    static int clipEnd(GuiAnimatorPanel panel, int cursor) {
        Session s = SESSIONS.get(panel);
        return s == null || s.source == null ? cursor : cursor + s.source.size() - 1;
    }

    public static void advance(GuiAnimatorPanel panel) {
        if (panel == null) return;
        String limb = selectedLimb(panel);
        int tick = panel.panel == null || panel.panel.timeline == null ? -1 : panel.panel.timeline.getCurrentTick();
        if (tick < 0) {
            try {
                tick = TICK.getInt(panel);
            } catch (IllegalAccessException e) {
                tick = -1;
            }
        }
        advanceAt(panel, limb, tick);
    }

    public static void cancel(GuiAnimatorPanel panel) {
        if (panel != null && SESSIONS.remove(panel) != null) {
            message("blockbuster.layers.cancelled");
        }
    }

    private static void advanceAt(GuiAnimatorPanel panel, String limb, int tick) {
        if (panel == null) return;
        if (panel.isPlaying()) {
            message("blockbuster.layers.pause_first");
            return;
        }
        Session session = SESSIONS.get(panel);
        GuiRecordingEditorPanel editor = panel.panel;
        if (editor != null && editor.timeline != null) {
            int cursor = editor.timeline.getCurrentTick();
            if (cursor >= 0) tick = cursor;
        }
        Record record = editor == null ? null : editor.record;
        if (record == null || tick < 0 || tick >= record.actions.size()) {
            message("blockbuster.layers.invalid_record");
            return;
        }

        if (session == null) {
            if (limb == null || limb.isEmpty()) {
                message("blockbuster.layers.select_limb");
                return;
            }
            Session next = new Session(record, tick, limb);
            SESSIONS.put(panel, next);
            message("blockbuster.layers.source_start", tick, limb);
            return;
        }

        if (session.source == null) {
            captureSource(panel, session, record, tick);
            return;
        }

        if (!session.limb.equals(limb)) {
            message("blockbuster.layers.destination_limb", session.limb);
            return;
        }
        bake(panel, session, record, tick);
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
            MorphSampler sampler = new MorphSampler(record, range.start, panel.getBaseMorph());
            for (int offset = 0; offset < range.length(); offset++) {
                AbstractMorph resolved = sampler.at(range.sourceTick(offset));
                if (!(resolved instanceof CustomMorph)) {
                    throw new IllegalStateException("source morph is not a custom model");
                }
                CustomMorph morph = (CustomMorph) resolved;
                if (morph.model == null) morph.updateModel();
                if (morph.model == null) throw new IllegalStateException("source model is unavailable");
                String currentModel = morph.getKey();
                if (currentModel == null) throw new IllegalStateException("source model key is unavailable");
                if (model == null) model = currentModel;
                if (!model.equals(currentModel)) throw new IllegalStateException("source model changes in range");

                ModelPose pose = PoseKeyframes.currentPose(morph, entity);
                ModelTransform transform = pose == null ? null : pose.limbs.get(session.limb);
                if (transform == null) throw new IllegalStateException("source limb is unavailable");
                transforms.add(transform.clone());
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
            MorphSampler sampler = new MorphSampler(record, destinationStart, panel.getBaseMorph());
            for (int offset = 0; offset < range.length(); offset++) {
                int targetTick = range.destinationTick(destinationStart, offset);
                AbstractMorph resolved = sampler.at(targetTick);
                if (!(resolved instanceof CustomMorph)) throw new IllegalStateException("target morph is not a custom model");
                CustomMorph base = (CustomMorph) resolved;
                if (base.model == null) base.updateModel();
                if (base.model == null || !session.sourceModel.equals(base.getKey())) {
                    throw new IllegalStateException("target model is incompatible");
                }

                ModelPose basePose = PoseKeyframes.currentPose(base, entity);
                ModelPose merged = LayerPose.overlayLimb(basePose, session.source.get(offset), session.limb);
                if (merged == null) throw new IllegalStateException("target limb is unavailable");

                actions.add(frozenFrame(base, merged));
            }

            // A zero-duration layer key replaces the interpolation predecessor. Replay
            // the unedited baseline through its next stable pose before handing back.
            for (int tick = destinationStart + range.length(); tick < record.actions.size(); tick++) {
                AbstractMorph resolved = sampler.at(tick);
                if (!(resolved instanceof CustomMorph)) {
                    if (sampler.current != null && sampler.current.tick == tick && PoseKeyframes.duration(sampler.current.action) == 0) break;
                    throw new IllegalStateException("Unsupported recovery pose");
                }
                if (tick - destinationStart - range.length() >= LayerRange.MAX_FRAMES) {
                    throw new IllegalStateException("Base transition too long");
                }
                ModelPose pose = PoseKeyframes.currentPose(resolved, entity);
                if (pose == null) throw new IllegalStateException("Missing recovery pose");
                actions.add(frozenFrame((CustomMorph) resolved, pose));
                if (sampler.current == null || tick >= PoseKeyframes.arrival(sampler.current.tick, sampler.current.action)) break;
            }
        } catch (RuntimeException e) {
            message("blockbuster.layers.destination_unsupported");
            return;
        }

        UndoHistory.beginBatch(panel);
        try {
            // Keep long clips out of a single Forge payload; history still sees one edit.
            for (int i = 0; i < actions.size(); i += 16) {
                ServerHandlerActionsChange.addActions(actions.subList(i, Math.min(i + 16, actions.size())),
                        record, destinationStart + i);
            }
            editorRefresh(panel, destinationStart);
            message("blockbuster.layers.applied", session.limb, destinationStart, destinationStart + range.length() - 1);
            SESSIONS.remove(panel);
        } catch (RuntimeException e) {
            message("blockbuster.layers.write_failed");
        } finally {
            UndoHistory.endBatch(panel);
        }
    }

    private static List<Action> frozenFrame(CustomMorph base, ModelPose pose) {
        CustomMorph baked = (CustomMorph) MorphUtils.copy(base);
        baked.customPose = baked.convertProp(pose);
        baked.animation.animates = false;
        baked.animation.duration = 0;
        baked.animation.progress = 0;
        baked.animation.paused = false;
        return Collections.<Action>singletonList(new MorphAction(baked));
    }

    private static void editorRefresh(GuiAnimatorPanel panel, int destinationStart) {
        panel.onShow();
        panel.panel.timeline.refresh();
        panel.panel.jumpTo(destinationStart);
    }

    private static String selectedLimb(GuiAnimatorPanel panel) {
        try {
            return (String) LIMB.get(panel);
        } catch (IllegalAccessException e) {
            return null;
        }
    }

    private static Field field(String name) {
        try {
            Field field = GuiAnimatorPanel.class.getDeclaredField(name);
            field.setAccessible(true);
            return field;
        } catch (ReflectiveOperationException e) {
            return null;
        }
    }

    private static void message(String key, Object... args) {
        String text = I18n.func_135052_a(key, args);
        if (!key.endsWith(".help")) AnimatorTools.notice(text);
        Minecraft mc = Minecraft.func_71410_x();
        if (mc.field_71439_g != null) {
            mc.field_71439_g.func_145747_a(new TextComponentString(text));
        }
    }

    private static final class Session {
        private final Record sourceRecord;
        private final int sourceStart;
        private final String limb;
        private LayerRange sourceRange;
        private String sourceModel;
        private List<ModelTransform> source;

        private Session(Record sourceRecord, int sourceStart, String limb) {
            this.sourceRecord = sourceRecord;
            this.sourceStart = sourceStart;
            this.limb = limb;
        }
    }

    private static final class MorphSampler {
        private final Record record;
        private int nextTick;
        private MorphKey current;
        private MorphKey previous;

        private final AbstractMorph fallback;

        private MorphSampler(Record record, int firstTick, AbstractMorph fallback) {
            this.fallback = fallback;
            this.record = record;
            this.nextTick = firstTick;
            this.current = key(record.seekMorphAction(firstTick - 1, null));
            this.previous = this.current == null ? null : key(record.seekMorphAction(this.current.tick, this.current.action));
        }

        private AbstractMorph at(int tick) {
            if (tick < this.nextTick || tick >= this.record.actions.size()) {
                throw new IllegalArgumentException("Morph samples must be requested in timeline order");
            }
            while (this.nextTick <= tick) {
                List<Action> frame = this.record.actions.get(this.nextTick);
                if (frame != null) {
                    for (Action action : frame) {
                        if (action instanceof MorphAction) {
                            this.previous = this.current;
                            this.current = new MorphKey(this.nextTick, (MorphAction) action);
                        }
                    }
                }
                this.nextTick++;
            }
            if (this.current == null) {
                AbstractMorph morph = this.fallback == null ? null : PoseKeyframes.converter.apply(MorphUtils.copy(this.fallback));
                MorphUtils.pause(morph, null, tick);
                return morph;
            }

            AbstractMorph before = this.previous == null ? (fallback == null ? null : PoseKeyframes.converter.apply(MorphUtils.copy(fallback)))
                : PoseKeyframes.converter.apply(MorphUtils.copy(this.previous.action.morph));
            int previousOffset = this.current.tick - (this.previous == null ? 0 : this.previous.tick);
            AbstractMorph morph = PoseKeyframes.converter.apply(MorphUtils.copy(this.current.action.morph));
            MorphUtils.pause(before, null, previousOffset);
            MorphUtils.pause(morph, before, tick - this.current.tick);
            return morph;
        }

        private static MorphKey key(FoundAction found) {
            return found == null ? null : new MorphKey(found.tick, found.action);
        }
    }

    private static final class MorphKey {
        private final int tick;
        private final MorphAction action;

        private MorphKey(int tick, MorphAction action) {
            this.tick = tick;
            this.action = action;
        }
    }
}
