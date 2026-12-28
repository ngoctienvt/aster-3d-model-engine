shader_type spatial;
render_mode cull_disabled, ambient_light_disabled, specular_disabled;

// Stylized figurine / high-end chibi shader. Indices follow Slots.CHIBI:
// 0=porcelain, 1=chibi-skin, 2=chibi-eye, 3=brocade, 4=tress, 5=jade
uniform int layer = 0;
uniform vec3 sunshine = vec3(-0.48, 0.64, 0.58);
uniform vec4 dye_hair : source_color = vec4(0.0);
uniform vec4 dye_fabric : source_color = vec4(0.0);
uniform vec4 dye_iris : source_color = vec4(0.0);
uniform vec4 dye_skin : source_color = vec4(0.0);
uniform vec4 dye_gold : source_color = vec4(0.0);
uniform sampler2D detail_map : source_color, filter_linear_mipmap, repeat_disable;
uniform float detail_mix : hint_range(0.0, 1.0) = 0.0;

varying vec3 world_pos;
varying vec3 base_albedo;
varying float metal_weight;
varying vec3 face_forward;

vec3 chibi_eye_paint(vec2 uv) {
    // uv in [0..1]: center=(0.5, 0.5), +y is UP in iris coords
    vec2 p = (uv - 0.5) * vec2(2.0, -2.0);
    float r = length(p);
    float a = atan(p.y, p.x);

    // Warm ivory sclera with soft lavender-peach upper eyelid cast shadow
    vec3 sclera = mix(vec3(0.99, 0.96, 0.94), vec3(0.76, 0.67, 0.72), smoothstep(0.05, 0.85, p.y));
    sclera *= 1.0 - 0.12 * smoothstep(0.62, 1.12, abs(p.x));

    // Base amber-gold iris color (rich honey-chestnut top -> glowing amber-gold lower crescent)
    vec3 iris_hue = mix(vec3(0.84, 0.48, 0.08), dye_iris.rgb, dye_iris.a);
    vec3 iris_deep = iris_hue * vec3(0.22, 0.13, 0.08);
    vec3 iris_glow = min(iris_hue * vec3(1.48, 1.34, 0.68) + vec3(0.20, 0.14, 0.01), vec3(1.0));

    // Vertical gradient: deep espresso-amber top under upper lash -> radiant honey-gold lower crescent
    float top_shade = smoothstep(-0.48, 0.64, p.y);
    vec3 eye = mix(iris_glow, iris_deep, top_shade);

    // Crisp radial amber-gold iris fibers
    float rays = 0.5 + 0.5 * sin(a * 36.0 + 1.8 * sin(a * 12.0)) * 0.65 + 0.35 * cos(a * 62.0 - r * 5.0);
    float fiber_band = smoothstep(0.36, 0.64, r) * (1.0 - smoothstep(0.80, 0.96, r));
    eye += iris_hue * 0.28 * (rays - 0.35) * fiber_band * (1.0 - 0.45 * top_shade);

    // Radiant golden lower-arc crescent highlight inside iris
    float lower_arc = smoothstep(0.38, 0.60, r) * (1.0 - smoothstep(0.74, 0.92, r)) * smoothstep(-0.04, 0.66, -p.y);
    eye = mix(eye, iris_glow * 1.16, lower_arc * 0.68);

    // Dark rich limbal outer iris ring
    vec3 limbal = iris_deep * 0.44 + vec3(0.05, 0.022, 0.014);
    eye = mix(eye, limbal, smoothstep(0.80, 0.96, r));

    // Larger, sweeter deep espresso-black chibi pupil
    float pupil_r = length(p * vec2(1.06, 0.95) + vec2(0.0, -0.02));
    eye = mix(vec3(0.042, 0.020, 0.014), eye, smoothstep(0.41, 0.48, pupil_r));

    // Subtle soft warm reflection arc around pupil bottom
    float inner_ring = smoothstep(0.44, 0.50, pupil_r) * (1.0 - smoothstep(0.52, 0.62, pupil_r)) * smoothstep(-0.15, 0.55, -p.y);
    eye += iris_glow * 0.36 * inner_ring;

    // Blend iris onto sclera with clean anti-aliased edge
    vec3 col = mix(eye, sclera, smoothstep(0.96, 1.01, r));

    // Soft upper eyelid shadow across top of iris & sclera
    col *= 1.0 - 0.34 * smoothstep(0.28, 0.90, p.y);

    // Crisp glossy dual catchlights (large upper-left soft oval + small lower-right sparkle)
    float hi1 = 1.0 - smoothstep(0.185, 0.240, length((p - vec2(-0.34, 0.30)) * vec2(1.0, 1.15)));
    float hi2 = 1.0 - smoothstep(0.072, 0.105, length(p - vec2(0.36, -0.28)));
    float hi3 = 1.0 - smoothstep(0.045, 0.072, length(p - vec2(-0.48, 0.02)));
    col = mix(col, vec3(1.0, 0.99, 0.96), clamp(hi1 * 0.96 + hi2 * 0.85 + hi3 * 0.55, 0.0, 1.0));
    return col;
}

void vertex() {
    world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
    face_forward = normalize(MODELVIEW_MATRIX[2].xyz);
}

void fragment() {
    vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
    vec3 v = normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz);
    vec3 l = normalize(sunshine);
    float ndv = max(0.0, dot(n, v));
    float ndl = dot(n, l);
    vec3 h = normalize(l + v);
    float ndh = max(0.0, dot(n, h));

    vec3 col = COLOR.rgb;
    metal_weight = 0.0;

    if (layer == 0 || layer == 1) {
        // Porcelain chibi skin (layer 0 uses face map, layer 1 matches body/hands/ears)
        if (layer == 0 && detail_mix > 0.0) {
            vec4 face_tex = texture(detail_map, UV);
            col = mix(col, face_tex.rgb, face_tex.a * detail_mix);
        }
        vec3 skin_tint = mix(vec3(1.0), dye_skin.rgb / vec3(0.992, 0.875, 0.802), dye_skin.a);
        col *= skin_tint;
        // Soft silky wrap lighting with warm peach-rose subsurface shadow (zero grey muddiness!)
        float wrap = smoothstep(-0.68, 0.92, ndl);
        vec3 shadow_col = vec3(0.84, 0.64, 0.62);
        vec3 lit = col * mix(shadow_col, vec3(1.03, 1.01, 1.0), wrap);
        // Subtle peach subsurface scatter along terminator
        float sss_band = exp(-pow((ndl + 0.06) / 0.36, 2.0));
        lit += col * vec3(0.11, 0.045, 0.038) * sss_band;
        // Soft porcelain satin sheen & gentle rim
        float satin = pow(ndh, 24.0) * smoothstep(-0.1, 0.6, ndl) * 0.065;
        float rim = pow(1.0 - ndv, 3.2) * smoothstep(-0.2, 0.7, ndl) * 0.095;
        lit += vec3(1.0, 0.93, 0.88) * (satin + rim);
        base_albedo = lit;
        EMISSION = lit * 0.64 * mix(vec3(0.94, 0.91, 0.96), vec3(1.02, 1.0, 0.99), smoothstep(-0.5, 0.85, n.y));
    } else if (layer == 2) {
        // Luminous golden-amber chibi eyes
        vec3 eye = chibi_eye_paint(UV);
        float front_lit = 0.86 + 0.14 * smoothstep(-0.4, 0.8, ndl);
        base_albedo = eye * front_lit;
        EMISSION = base_albedo * 0.78;
    } else if (layer == 3) {
        // Luxury Hanfu silk brocade + metallic gold & vermilion embroidery
        // Optional fabric dye on saturated blue/indigo regions only (protects cream & crimson!)
        float sat_blue = smoothstep(0.03, 0.12, col.b - max(col.r, col.g * 0.92)) * (1.0 - smoothstep(0.42, 0.62, col.r));
        float peak = max(col.r, max(col.g, col.b));
        col = mix(col, dye_fabric.rgb * (peak * 2.15) + vec3(0.012, 0.014, 0.028), sat_blue * dye_fabric.a);

        // Micro silk weave grain
        vec2 weave = UV * vec2(260.0, 260.0);
        vec2 fw = fwidth(weave);
        vec2 att = vec2(1.0) - smoothstep(vec2(0.35), vec2(1.2), fw);
        float thread = dot(sin(weave * 3.14159), att) * 0.024;
        col *= 1.0 + thread;

        // Sample embroidery atlas when UV is inside [0..1] (negative UV = solid satin silk)
        if (detail_mix > 0.0 && UV.x >= 0.0 && UV.y >= 0.0) {
            vec4 emb = texture(detail_map, UV);
            // Detect golden metallic threads vs vermilion/damask silk threads
            float is_gold = smoothstep(0.45, 0.78, emb.a) * smoothstep(0.50, 0.70, emb.g) * smoothstep(0.20, 0.45, emb.r - emb.b);
            vec3 gold_tint = mix(emb.rgb, dye_gold.rgb * 1.15, dye_gold.a);
            vec3 emb_rgb = mix(emb.rgb, gold_tint, is_gold);
            col = mix(col, emb_rgb, emb.a * detail_mix);
            metal_weight = is_gold * emb.a * detail_mix;
        }

        // Smooth satin silk shading vs metallic antique-gold shading
        float wrap = smoothstep(-0.55, 0.88, ndl);
        vec3 cloth_shadow = vec3(0.46, 0.45, 0.60);
        vec3 silk_lit = col * mix(cloth_shadow, vec3(1.04, 1.02, 1.01), wrap);
        // Velvet-satin cloth rim & broad sheen
        float velvet = pow(1.0 - ndv, 2.6) * smoothstep(-0.35, 0.75, ndl);
        silk_lit += mix(col * 0.45, vec3(0.42, 0.50, 0.68), 0.35) * velvet * 0.26;
        silk_lit += col * pow(ndh, 14.0) * smoothstep(0.0, 0.7, ndl) * 0.14;

        // Metallic gold embroidery lighting
        float bounce = abs(n.y - 0.16 * n.x);
        vec3 gold_lit = col * mix(vec3(0.52, 0.36, 0.22), vec3(1.22, 1.06, 0.86), smoothstep(0.10, 0.28, bounce));
        gold_lit += vec3(0.72, 0.58, 0.34) * pow(ndh, 24.0) * smoothstep(-0.1, 0.7, ndl);
        gold_lit += vec3(0.46, 0.38, 0.24) * smoothstep(0.58, 0.74, bounce);

        base_albedo = mix(silk_lit, gold_lit, metal_weight);
        EMISSION = base_albedo * mix(0.56, 0.66, metal_weight) * mix(vec3(0.90, 0.89, 0.96), vec3(1.02, 1.01, 1.0), smoothstep(-0.5, 0.85, n.y));
    } else if (layer == 4) {
        // Silky glossy chibi hair (preserves snow-white silver bangs while tinting dark hair cleanly!)
        float lum = dot(col, vec3(0.299, 0.587, 0.114));
        float is_silver = smoothstep(0.48, 0.72, lum);
        // Dye only dark hair locks; keep snow-white silver accent bangs crisp and pure!
        vec3 dark_dyed = dye_hair.rgb * (0.35 + lum * 1.8) + vec3(0.015, 0.014, 0.024);
        col = mix(col, mix(dark_dyed, col, is_silver), dye_hair.a);

        // Fine strand grooves filtered cleanly with fwidth
        float strand_coord = UV.x * 58.0 + 0.65 * sin(UV.y * 10.0);
        float aa = 1.0 - smoothstep(0.45, 1.65, fwidth(strand_coord));
        float groove = sin(strand_coord * 3.14159) * 0.5 + 0.5;
        col *= 1.0 + (groove - 0.5) * 0.14 * aa;

        float wrap = smoothstep(-0.52, 0.90, ndl);
        vec3 shadow_col = mix(vec3(0.42, 0.43, 0.56), vec3(0.70, 0.73, 0.82), is_silver);
        vec3 lit = col * mix(shadow_col, vec3(1.04, 1.03, 1.05), wrap);

        // Glossy anisotropic chibi hair sheen band (rich glossy jet-black, not metallic grey!)
        float band1 = exp(-pow((abs(n.y - 0.28 + 0.08 * sin(UV.x * 12.0))) / 0.13, 2.0));
        float band2 = pow(ndh, 28.0);
        vec3 sheen_col = mix(vec3(0.16, 0.19, 0.26), vec3(0.32, 0.34, 0.38), is_silver);
        lit += sheen_col * (band1 * 0.42 + band2 * 0.58) * smoothstep(-0.08, 0.65, ndl) * (0.75 + 0.25 * groove * aa);
        lit += vec3(0.14, 0.18, 0.26) * pow(1.0 - ndv, 3.2) * smoothstep(-0.15, 0.7, ndl) * 0.35;

        base_albedo = lit;
        EMISSION = lit * 0.52;
    } else {
        // Layer 5: Translucent lustrous emerald jade
        float wrap = smoothstep(-0.60, 0.90, ndl);
        vec3 jade_deep = col * vec3(0.32, 0.54, 0.46);
        vec3 jade_glow = col * vec3(1.12, 1.24, 1.08) + vec3(0.06, 0.18, 0.11);
        vec3 lit = mix(jade_deep, jade_glow, wrap);
        // Subsurface jade edge glow & glossy specular
        float rim = pow(1.0 - ndv, 2.4);
        lit += vec3(0.18, 0.52, 0.36) * rim * 0.55;
        lit += vec3(0.85, 0.98, 0.90) * pow(ndh, 48.0) * smoothstep(-0.1, 0.6, ndl) * 0.85;
        base_albedo = lit;
        EMISSION = lit * 0.68;
    }

    ALBEDO = vec3(1.0);
}

void light() {
    vec3 n = NORMAL;
    float ndl = dot(n, LIGHT);
    float facing = max(dot(n, VIEW), 0.0);
    float self_shadow = smoothstep(0.12, 0.86, ATTENUATION);
    float ramp = smoothstep(-0.42, 0.88, ndl);
    float rim = pow(1.0 - facing, 3.4) * smoothstep(0.08, 0.68, ndl);
    float spec = pow(max(0.0, dot(n, normalize(LIGHT + VIEW))), mix(18.0, 34.0, metal_weight));

    float amount = 0.20;
    vec3 lc = base_albedo;
    if (layer == 0 || layer == 1) {
        amount = 0.17;
        self_shadow = mix(0.46, 1.0, self_shadow);
        rim *= 0.42;
    } else if (layer == 2) {
        amount = 0.10;
        ramp = 0.82;
        rim = 0.0;
        self_shadow = mix(0.65, 1.0, self_shadow);
    } else if (layer == 3) {
        lc += mix(vec3(0.14, 0.15, 0.20), vec3(0.86, 0.72, 0.40), metal_weight) * spec * mix(0.35, 1.0, metal_weight);
        amount = mix(0.22, 0.18, metal_weight);
    } else if (layer == 4) {
        lc += vec3(0.20, 0.22, 0.28) * spec * 0.45;
        amount = 0.16;
    } else {
        lc += vec3(0.75, 0.95, 0.85) * pow(max(0.0, dot(n, normalize(LIGHT + VIEW))), 48.0) * 0.7;
        amount = 0.18;
    }

    vec3 painted = lc * amount * (0.20 + 0.80 * ramp) + vec3(0.16, 0.18, 0.22) * rim;
    DIFFUSE_LIGHT += painted * LIGHT_COLOR * mix(0.42, 1.0, self_shadow);
}
