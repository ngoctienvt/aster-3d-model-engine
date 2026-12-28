// Adapted from ZaneAtega/Three-js-Anime-Shader (9fbe00e)
// https://github.com/ZaneAtega/Three-js-Anime-Shader
// Front-end bindings, safety guards, procedural maps and constants for Aster Atelier.
// Regenerate using forge/port-anime.py.
vec2 strokeOffset(vec3 viewPos, vec3 vNormal, float outlineInvBaseDistance, float outlineBaseDistance,
                  float outlineWidth, float colorG, float outlineWidthMult, float minOutlineWidth) {
    const float EPSILON = 0.000001;
    float distScale = 1.0 + abs(-viewPos.z * outlineInvBaseDistance - 1.0);
    if (-viewPos.z > outlineBaseDistance) distScale = min(distScale, 2.0);

    vec2 outlineDir = vNormal.xy * inversesqrt(dot(vNormal.xy, vNormal.xy) + EPSILON);
    return outlineDir * max(outlineWidth * colorG * outlineWidthMult, minOutlineWidth) * distScale;
}

vec3 burnOutline(vec3 baseColor, vec3 finalLighting, float outlineLightInfluence,
                 float outlineBurnStrength, float outlineMaxBrightness) {
    const float EPSILON = 0.000001;
    vec3 burnOlColor = mix(vec3(1.0), finalLighting, outlineLightInfluence);

    vec3 colorBurn = 1.0 - (1.0 - baseColor) / max(baseColor, EPSILON);
    burnOlColor *= mix(baseColor, colorBurn, outlineBurnStrength);

    float brightness = max(burnOlColor.r, max(burnOlColor.g, burnOlColor.b));
    burnOlColor *= min(outlineMaxBrightness / max(brightness, EPSILON), 1.0);
    return max(burnOlColor,vec3(0.));
}
