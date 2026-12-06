#version 150

// Deferred spotlight: positions come from the depth buffer and are relative to the camera.
uniform sampler2D ColorSampler;
uniform sampler2D DepthSampler;
uniform mat4 InvViewProj;
uniform vec3 LightPos;
uniform vec3 LightDir;
uniform vec3 LightColor;
uniform vec4 LightParams; // intensity, range in blocks, cos(inner), cos(outer)

in vec2 texCoord;

out vec4 fragColor;

vec3 positionAt(vec2 uv, float depth) {
    vec4 p = InvViewProj * vec4(uv * 2.0 - 1.0, depth * 2.0 - 1.0, 1.0);
    return p.xyz / p.w;
}

void main() {
    vec3 base = texture(ColorSampler, texCoord).rgb;
    float depth = texture(DepthSampler, texCoord).r;
    vec3 p = positionAt(texCoord, depth);
    vec3 ray = normalize(positionAt(texCoord, 1.0));
    vec3 color = base;

    if (depth < 1.0) {
        vec3 toLight = LightPos - p;
        float dist = length(toLight);
        vec3 l = toLight / max(dist, 1e-4);
        float cone = smoothstep(LightParams.w, LightParams.z, dot(-l, LightDir));
        float fade = clamp(1.0 - dist / LightParams.y, 0.0, 1.0);
        float falloff = fade * fade / (1.0 + 0.35 * dist * dist);
        // Flat normal from neighbouring depth samples, turned toward the camera.
        vec3 n = normalize(cross(dFdx(p), dFdy(p)));
        if (dot(n, p) > 0.0) n = -n;
        float k = LightParams.x * cone * falloff * max(dot(n, l), 0.0);
        // The frame only holds albedo * dim Minecraft light, so the lit part is a gain on it; the
        // small additive term keeps near-black texels from staying black and pulls the result white.
        color += LightColor * k * (base + 0.012);
    }

    // The LED itself: a hot core plus a soft halo, visible from in front unless something covers it.
    float along = dot(LightPos, ray);
    if (along > 0.0 && along < length(p) + 0.04) {
        float miss = length(LightPos - ray * along);
        float facing = max(dot(LightDir, -normalize(LightPos)), 0.0);
        float core = exp(-pow(miss / 0.012, 2.0)) * 4.0;
        float halo = exp(-miss / along * 45.0) * 0.35;
        color += LightColor * facing * (core + halo);
    }
    fragColor = vec4(color, 1.0);
}
