#version 150
uniform sampler2D SceneColour, SceneDepth;
uniform vec4 Lens;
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
    float weight = 1.0;
    for (int i = 0; i < 12; ++i) {
        float t = float(i) + 0.5;
        vec2 disc = sqrt(t / 12.0) * vec2(cos(t * 2.39996), sin(t * 2.39996));
        vec2 at = clamp(uv + radius * disc / size, 0.0, 1.0);
        float gate = 1.0 - 0.85 * smoothstep(0.06, 0.38, abs(error - focusError(at)));
        sum += texture(SceneColour, at).rgb * gate;
        weight += gate;
    }
    vec2 corner = uv - 0.5;
    fragColor = vec4(sum / weight * (1.0 - 0.19 * dot(corner, corner)), 1.0);
}
