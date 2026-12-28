// Adapted from ZaneAtega/Three-js-Anime-Shader (9fbe00e)
// https://github.com/ZaneAtega/Three-js-Anime-Shader
// Front-end bindings, safety guards, procedural maps and constants for Aster Atelier.
// Regenerate using forge/port-anime.py.
float faceShadow(sampler2D faceSdf, vec2 vUv, vec3 lightDir, vec3 headRight, vec3 headForward, float faceShadowWidth) {
    const float EPSILON = 0.000001;
    float RdotL = dot(headRight, lightDir);
    RdotL = (RdotL < 0.0 ? -1.0 : 1.0) * max(abs(RdotL), 0.05); // The nose should always have some shadow on one side

    vec2 headLightDir = vec2(RdotL, dot(headForward, lightDir));
    headLightDir *= inversesqrt(max(dot(headLightDir, headLightDir), EPSILON));
    float angle = acos(clamp(headLightDir.y,-1.,1.)) * 0.63662; // 2.0 / PI

    vec4 sdf = texture(faceSdf, vec2(RdotL >= 0.0 ? vUv.x : 1.0 - vUv.x, vUv.y));

    float thresholdF = mix(-faceShadowWidth, 1.0 + faceShadowWidth, clamp(angle, 0.0, 1.0));
    float thresholdB = mix(-faceShadowWidth, 1.0 + faceShadowWidth, clamp(angle - 1.0, 0.0, 1.0));

    float sdfBlend = smoothstep(0.88, 1.12, angle);
    float thr = mix(thresholdF, thresholdB, sdfBlend);
    float faceLit = smoothstep(thr - faceShadowWidth, thr + faceShadowWidth, mix(sdf.r, sdf.a, sdfBlend));
    return faceLit;
}

vec2 eyeParallax(vec2 vUv, vec3 vViewDir, vec3 vTangent, vec3 vBitangent, float eyeDepth) {
    vec2 eyeUv = vUv - vec2(dot(vViewDir, vTangent), dot(vViewDir, vBitangent)) * eyeDepth;
    return eyeUv;
}

vec2 bangDirection(vec3 lightDir, float NdotL) {
    vec2 bangsDir = (lightDir.xy * NdotL + vec2(0.0, 1.0) * 0.5); // artistic top-light contribution
    return bangsDir*inversesqrt(max(dot(bangsDir,bangsDir),.000001));
}

const vec3 LUM = vec3(0.2126, 0.7152, 0.0722);
vec3 adjustSat(vec3 c, float sat) { return mix(vec3(dot(c, LUM)), c, sat); }

vec3 bangShade(vec3 color, float ssShadowBrightness, float ssShadowSaturation, float bangsShadowMask) {
    color = mix(color, adjustSat(color * ssShadowBrightness, ssShadowSaturation), bangsShadowMask);
    return color;
}
