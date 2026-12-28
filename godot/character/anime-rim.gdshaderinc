// Adapted from ZaneAtega/Three-js-Anime-Shader (9fbe00e)
// https://github.com/ZaneAtega/Three-js-Anime-Shader
// Front-end bindings, safety guards, procedural maps and constants for Aster Atelier.
// Regenerate using forge/port-anime.py.
float animeRim(float facing, float NdotL, float rimLightThreshold, float rimThreshold) {
    float rimIntensity;
    rimIntensity = facing * pow(NdotL, rimLightThreshold);
    rimIntensity = smoothstep(rimThreshold - 0.01, rimThreshold + 0.01, rimIntensity);
    return rimIntensity;
}
