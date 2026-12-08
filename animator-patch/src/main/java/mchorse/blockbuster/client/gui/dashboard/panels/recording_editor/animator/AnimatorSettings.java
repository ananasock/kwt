package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

import mchorse.blockbuster.network.server.recording.actions.ServerHandlerActionsChange;
import mchorse.mclib.config.values.ValueBoolean;
import mchorse.mclib.utils.Interpolation;
import mchorse.metamorph.api.morphs.utils.Animation;

/** Animator options registered in Blockbuster's own settings (General). */
public final class AnimatorSettings {
    /** McLib has no spline curve for poses; its smoothest general-purpose ease is Cubic In/Out. */
    public static final Interpolation SPLINE = Interpolation.CUBIC_INOUT;

    private static ValueBoolean splineDefault;

    private AnimatorSettings() {}

    /** Injected into Blockbuster's config registration. */
    public static void bindSpline(ValueBoolean value) {
        splineDefault = value;
        value.clientSide();
    }

    public static boolean splineByDefault() {
        return splineDefault == null || !Boolean.FALSE.equals(splineDefault.get());
    }

    /** A key still on the stock Linear curve takes the default; a curve the user chose is kept. */
    public static boolean applyDefault(Animation animation) {
        if (animation == null || animation.interp != Interpolation.LINEAR || !splineByDefault()) return false;
        animation.interp = SPLINE;
        return true;
    }

    /** Hooked onto the keys {@code PoseKeyframes.ensureKey} newly creates. */
    public static PoseKeyframes.Key fresh(PoseKeyframes.Key key, mchorse.blockbuster.recording.data.Record record,
            PoseKeyframes.Sink sink) {
        if (key != null && applyDefault(key.animation()) && sink == PoseKeyframes.SERVER) {
            ServerHandlerActionsChange.editAction(key.action, record, key.tick, key.index);
        }
        return key;
    }
}
