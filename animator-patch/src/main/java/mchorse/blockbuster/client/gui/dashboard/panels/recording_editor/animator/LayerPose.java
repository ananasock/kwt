package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

import mchorse.blockbuster.api.ModelPose;
import mchorse.blockbuster.api.ModelTransform;

/** Immutable masked merge: only the named limb's transform is taken from the layer. */
public final class LayerPose {
    private LayerPose() {}

    public static ModelPose overlayLimb(ModelPose base, ModelPose layer, String limb) {
        return layer == null ? null : overlayLimb(base, layer.limbs.get(limb), limb);
    }

    public static ModelPose overlayLimb(ModelPose base, ModelTransform source, String limb) {
        if (base == null || source == null || limb == null || limb.isEmpty()) {
            return null;
        }

        ModelTransform destination = base.limbs.get(limb);
        if (!valid(destination) || !valid(source)) {
            return null;
        }

        ModelPose merged = base.copy();
        ModelTransform result = merged.limbs.get(limb);
        result.translate = destination.translate.clone();
        result.scale = destination.scale.clone();
        result.rotate = destination.rotate.clone();
        copy3(source.translate, result.translate);
        copy3(source.scale, result.scale);
        copy3(source.rotate, result.rotate);
        return merged;
    }

    private static boolean valid(ModelTransform transform) {
        return transform != null && finite3(transform.translate) && finite3(transform.scale) && finite3(transform.rotate);
    }

    private static boolean finite3(float[] values) {
        if (values == null || values.length < 3) {
            return false;
        }
        for (int i = 0; i < 3; i++) {
            if (Float.isNaN(values[i]) || Float.isInfinite(values[i])) {
                return false;
            }
        }
        return true;
    }

    private static void copy3(float[] from, float[] to) {
        System.arraycopy(from, 0, to, 0, 3);
    }
}
