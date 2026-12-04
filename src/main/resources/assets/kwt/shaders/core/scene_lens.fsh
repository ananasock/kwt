#version 150
uniform sampler2D SceneColour, SceneDepth;
uniform vec4 Lens;
uniform vec2 FieldGlow;
in vec2 uv;
out vec4 fragColor;

float focusError(vec2 at) {
    float ndc = texture(SceneDepth, at).r * 2.0 - 1.0;
    return 1.0 - Lens.x * (ndc + Lens.z) / Lens.w;
}
void main() {
    vec2 size = vec2(textureSize(SceneColour, 0));
    float error = focusError(uv);
    float radius = min(6.0, abs(error) * Lens.y) * size.y / 720.0;
    vec3 sum = texture(SceneColour, uv).rgb;
    vec3 veil = vec3(0);
    float weight = 1.0;
    for (int i = 0; i < 12; ++i) {
        float t = float(i) + 0.5;
        vec2 disc = sqrt(t / 12.0) * vec2(cos(t * 2.39996), sin(t * 2.39996));
        vec2 at = clamp(uv + radius * disc / size, 0.0, 1.0);
        float gate = 1.0 - 0.85 * smoothstep(0.06, 0.38, abs(error - focusError(at)));
        sum += texture(SceneColour, at).rgb * gate;
        weight += gate;
        // Wide highlights bloom into surrounding pixels, not across the depth buffer itself.
        if (FieldGlow.y > 0.0) {
            vec3 light = texture(SceneColour, clamp(uv + FieldGlow.x * disc / 720.0
                         * vec2(size.y / size.x, 1.0), 0.0, 1.0)).rgb;
            veil += max(light - vec3(0.15), vec3(0)) * (1.0 - 0.35 * dot(disc, disc));
        }
    }
    vec2 corner = uv - 0.5;
    fragColor = vec4((sum / weight + veil * (FieldGlow.y / 12.0)) * (1.0 - 0.19 * dot(corner, corner)), 1.0);
}
