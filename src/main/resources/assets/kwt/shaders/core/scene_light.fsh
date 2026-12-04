#version 150
uniform sampler2D SceneColour, SceneDepth, Visibility;
uniform mat4 WorldFromClip;
uniform vec3 Eye, FieldOrigin, FieldSize, KeyColour, FillColour, Ambient;
uniform vec4 Key, Fill, Subject;
in vec2 uv;
out vec4 fragColor;

vec2 sliceUV(vec3 p, float y) {
    vec2 tile = vec2(mod(y, 8.0), floor(y / 8.0));
    return (tile * FieldSize.xz + p.xz + 0.5) / vec2(textureSize(Visibility, 0));
}
vec4 field(vec3 world) {
    vec3 p = clamp((world - FieldOrigin) * 16.0 - 0.5, vec3(0), FieldSize - 1.0);
    float y = floor(p.y);
    return mix(texture(Visibility, sliceUV(p, y)),
               texture(Visibility, sliceUV(p, min(y + 1.0, FieldSize.y - 1.0))), fract(p.y));
}
float lamp(vec4 source, vec3 p, vec3 n, float visibility) {
    vec3 v = source.xyz - p;
    float d2 = max(dot(v, v), 0.0001);
    float face = max(0.0, dot(n, v * inversesqrt(d2)));
    return (0.08 + 0.92 * face) * visibility / (1.0 + d2 / (source.w * source.w));
}
void main() {
    vec4 base = texture(SceneColour, uv);
    float depth = texture(SceneDepth, uv).r;
    vec4 local = WorldFromClip * vec4(uv * 2.0 - 1.0, depth * 2.0 - 1.0, 1.0);
    vec3 p = local.xyz / local.w + Eye;
    vec3 normal = cross(dFdx(p), dFdy(p));
    vec3 n = normal * inversesqrt(max(dot(normal, normal), 1e-16));
    if (dot(n, Eye - p) < 0.0) n = -n;
    vec3 tc = (p - FieldOrigin) * 16.0;
    if (depth >= 1.0 || any(lessThan(tc, vec3(0))) || any(greaterThan(tc, FieldSize))) {
        fragColor = base;
        return;
    }
    // Offset toward free space so a face doesn't shadow itself in the one-model-pixel field.
    vec3 vis = field(p + n * (0.85 / 16.0)).rgb;
    float ao = mix(0.48, 1.04, smoothstep(0.12, 0.97, vis.b));
    vec3 direct = KeyColour * lamp(Key, p, n, vis.r) + FillColour * lamp(Fill, p, n, vis.g);
    float albedo = max(base.r, max(base.g, base.b));
    vec3 exposure = Ambient * ao + direct * mix(1.35, 0.63, smoothstep(0.20, 0.85, albedo));
    if (Subject.w > 0.0) {
        float nearFigure = 1.0 - smoothstep(0.40, 1.05, length((p - Subject.xyz) / Subject.w));
        vec3 lightDir = normalize(Key.xyz - p);
        float facing = clamp((dot(n, lightDir) + 0.2) / 1.2, 0.0, 1.0);
        float key = vis.r * facing;
        // In the close-up the TV is the key; the lap and the insides of the sleeves see very little fill.
        vec3 close = vec3(0.22, 0.23, 0.21) * ao + vec3(0.98, 0.97, 0.94) * key
                   + vec3(0.15, 0.17, 0.18) * vis.g * max(n.y, 0.0);
        exposure = mix(exposure, close, nearFigure * 0.68);
    }
    float emitted = smoothstep(0.1, 0.8, field(p).a);
    float luma = dot(base.rgb, vec3(0.2126, 0.7152, 0.0722));
    vec3 ink = mix(base.rgb, vec3(luma), 0.28 * (1.0 - smoothstep(0.02, 0.31, luma)));
    fragColor = vec4(mix(min(ink * exposure, vec3(1.0)), base.rgb, emitted), base.a);
}
