import mchorse.blockbuster.api.ModelPose;
import mchorse.blockbuster.api.ModelTransform;
import mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator.LayerPose;

public final class LayerPoseTest {
    public static void main(String[] args) {
        ModelPose base = pose("arm", 1.0f, "leg", 2.0f);
        base.size = new float[] {1.0f, 2.0f, 3.0f};
        ModelPose source = pose("arm", 10.0f, "leg", 20.0f);

        ModelPose merged = LayerPose.overlayLimb(base, source, "arm");
        check(merged != null, "supported limb merge");
        check(merged.limbs.get("arm").translate[0] == 10.0f, "selected transform copied");
        check(merged.limbs.get("leg").translate[0] == 2.0f, "unselected limb preserved");
        check(merged.size[1] == 2.0f, "model size preserved");
        check(base.limbs.get("arm").translate[0] == 1.0f, "base is not mutated");
        merged.limbs.get("arm").translate[0] = 99.0f;
        check(base.limbs.get("arm").translate[0] == 1.0f, "merged transform is independent");
        check(LayerPose.overlayLimb(base, source, "missing") == null, "unknown limb rejected");

        source.limbs.get("arm").rotate[0] = Float.NaN;
        check(LayerPose.overlayLimb(base, source, "arm") == null, "non-finite pose rejected");
        check(base.limbs.get("arm").translate[0] == 1.0f, "rejected merge leaves base unchanged");
        System.out.println("LayerPoseTest passed");
    }

    private static ModelPose pose(String limbA, float valueA, String limbB, float valueB) {
        ModelPose pose = new ModelPose();
        pose.limbs.put(limbA, transform(valueA));
        pose.limbs.put(limbB, transform(valueB));
        return pose;
    }

    private static ModelTransform transform(float value) {
        ModelTransform transform = new ModelTransform();
        transform.translate = new float[] {value, value + 1, value + 2};
        transform.scale = new float[] {value + 3, value + 4, value + 5};
        transform.rotate = new float[] {value + 6, value + 7, value + 8};
        return transform;
    }

    private static void check(boolean value, String name) {
        if (!value) throw new AssertionError(name);
    }
}
