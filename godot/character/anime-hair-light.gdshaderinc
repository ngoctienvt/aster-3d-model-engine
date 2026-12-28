// Adapted from ZaneAtega/Three-js-Anime-Shader (9fbe00e)
// https://github.com/ZaneAtega/Three-js-Anime-Shader
// Front-end bindings, safety guards, procedural maps and constants for Aster Atelier.
// Regenerate using forge/port-anime.py.
float hairShade(float hairHalfNdotL, vec3 hm, vec3 hairOffset, vec2 hairShadow) {
    float halfLambert = hairHalfNdotL + 0.5;
    float offset = hairOffset.x * pow(hm.g * hairOffset.y, hairOffset.z);
    float solid = 1.;
    float lightIntensity;
    lightIntensity = smoothstep(0.0, 1.0, (halfLambert - hairShadow.x + hairShadow.y + offset) / (hairShadow.y * 2.0)) * solid;
    return lightIntensity;
}

vec3 hairBand(vec3 c, vec3 ramp, float mask, float lit, float bandAdd) {
    vec3 r = ramp * 2.0 - 1.0;
    vec3 added = r * (mask * lit);

    // Dark ramp values multiply, bright ones add or screen
    return mix(
        c * (1.0 + mask * r),
        mix(1.0 - (1.0 - added) * (1.0 - c), added + c, bandAdd),
        step(vec3(0.5), ramp)
    );
}

vec3 strandBands(vec2 uvMap, vec3 normal, vec3 vViewDir, mat4 cameraView, float grazing, float n0, float n1) {
    const float EPSILON = 0.00001;
    vec3 bandFlow = vec3(.23,.12,.1);
    vec3 bandEdge = vec3(.046,-.04,.017);
    vec3 bandPos = vec3(.54,.583,.466);
    vec3 bandArea = vec3(.8,.65,.93);
    vec3 bandScale = vec3(.39,.49,.34);
    vec3 bandWidth = vec3(.079,.026,.024);
    vec3 bandMute = vec3(.84,.78,.77);
    vec3 bandDown = vec3(.049,.025,.024);
    vec3 bandUp = vec3(.031,.015,.011);
    vec3 bandNoiseOffset = vec3(1.,.7,.5);
    vec3 bandUseNoise = vec3(.35,.54,.61);
    vec2 horizontalNormal = normal.xz * inversesqrt(dot(normal.xz, normal.xz) + EPSILON);
    float horizontalFacing = dot(horizontalNormal, vViewDir.xz);

    float pitch = (cameraView * vec4(0.0, 1.0, 0.0, 0.0)).z;
    vec3 pos = uvMap.y - bandFlow * pitch + bandEdge * grazing;
    vec3 d = pos - bandPos;
    vec3 above = step(bandPos, pos);

    vec3 soft = clamp(bandArea * (horizontalFacing * 2.0 - 1.0) + (1.0 - horizontalFacing), bandScale, vec3(1.0));
    vec3 mute = (clamp(abs(d) / max(bandWidth, EPSILON), 0.0, 1.0) - 1.0) * bandMute + 1.0;
    vec3 shift = mix(bandDown, bandUp, above) * (n1 * (above * bandNoiseOffset + bandUseNoise) + n0) * mute;
    vec3 u = clamp((d + soft * bandWidth + shift) / max(bandWidth * soft * 2.0, EPSILON), 0.0, 1.0);
    return u;
}
