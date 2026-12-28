// MIT adaptations from V-Sekai/Godot-MToon-Shader and atzuk4451/FlexibleToonShaderGD-4.0.
// See anime-licenses.txt. Regenerate with forge/port-godot.py.
float mtoonShade(float dotNL, float lightAttenuation, float shadingGrade, float _ShadeShift, float _ShadeToony) {
    const float EPS_COL = 0.00001;
    float lightIntensity;
    lightIntensity = dotNL; // [-1, +1]
    lightIntensity = lightIntensity * 0.5 + 0.5; // from [-1, +1] to [0, 1]
    lightIntensity = lightIntensity * lightAttenuation; // receive shadow
    lightIntensity = lightIntensity * shadingGrade; // darker
    lightIntensity = lightIntensity * 2.0 - 1.0; // from [0, 1] to [-1, +1]
    // tooned. mapping from [minIntensityThreshold, maxIntensityThreshold] to [0, 1]
    float maxIntensityThreshold = mix(1., _ShadeShift, _ShadeToony);
    float minIntensityThreshold = _ShadeShift;
    lightIntensity = clamp((lightIntensity - minIntensityThreshold) / max(EPS_COL, (maxIntensityThreshold - minIntensityThreshold)),0.0,1.0);
    return lightIntensity;
}

float fabricBands(float NdotL, float attenuation, float wrap, float steepness, int cuts) {
    float diffuse_amount = NdotL + (attenuation - 1.0) + wrap;
    diffuse_amount *= steepness;
    float cuts_inv = 1.0 / float(cuts);
    float diffuse_stepped = clamp(diffuse_amount + mod(1.0 - diffuse_amount, cuts_inv), 0.0, 1.0);
    return diffuse_stepped;
}

float split_specular(float specular) {
    return step(0.5, specular);
}
