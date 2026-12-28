// MIT adaptation from EMBYRDEV/godot-toon-outline, Forward+.
// See anime-licenses.txt. Regenerate with forge/port-godot.py.
struct UVNeighbors {
    vec2 center;
    vec2 left;     vec2 right;     vec2 up;          vec2 down;
    vec2 top_left; vec2 top_right; vec2 bottom_left; vec2 bottom_right;
};

struct NeighborDepthSamples {
    float c_d;
    float l_d;  float r_d;  float u_d;  float d_d;
    float tl_d; float tr_d; float bl_d; float br_d;
};

UVNeighbors getNeighbors(vec2 center, float width, vec2 texel) {
    vec2 h_offset = vec2(width * texel.x, 0.0);
    vec2 v_offset = vec2(0.0, width * texel.y);
    UVNeighbors n;
    n.center = center;
    n.left   = center - h_offset;
    n.right  = center + h_offset;
    n.up     = center - v_offset;
    n.down   = center + v_offset;
    n.top_left     = center - (h_offset - v_offset);
    n.top_right    = center + (h_offset - v_offset);
    n.bottom_left  = center - (h_offset + v_offset);
    n.bottom_right = center + (h_offset + v_offset);
    return n;
}

float getLinearDepth(float depth, vec2 uv, mat4 inv_proj) {
    vec3 ndc = vec3(uv * 2.0 - 1.0, depth);
    vec4 view = inv_proj * vec4(ndc, 1.0);
    view.xyz /= view.w;
    return -view.z;
}

NeighborDepthSamples getLinearDepthSamples(UVNeighbors uvs, sampler2D depth_tex, mat4 invProjMat) {
    NeighborDepthSamples result;
    result.c_d  = getLinearDepth(texture(depth_tex, uvs.center).r, uvs.center, invProjMat);
    result.l_d  = getLinearDepth(texture(depth_tex, uvs.left).r  , uvs.left  , invProjMat);
    result.r_d  = getLinearDepth(texture(depth_tex, uvs.right).r , uvs.right , invProjMat);
    result.u_d  = getLinearDepth(texture(depth_tex, uvs.up).r    , uvs.up    , invProjMat);
    result.d_d  = getLinearDepth(texture(depth_tex, uvs.down).r  , uvs.down  , invProjMat);
    result.tl_d = getLinearDepth(texture(depth_tex, uvs.top_left).r, uvs.top_left, invProjMat);
    result.tr_d = getLinearDepth(texture(depth_tex, uvs.top_right).r, uvs.top_right, invProjMat);
    result.bl_d = getLinearDepth(texture(depth_tex, uvs.bottom_left).r, uvs.bottom_left, invProjMat);
    result.br_d = getLinearDepth(texture(depth_tex, uvs.bottom_right).r, uvs.bottom_right, invProjMat);
    return result;
}

float detectEdgesNormal(UVNeighbors uvs, sampler2D normTex){
    vec3 n_u = texture(normTex, uvs.up).xyz;
    vec3 n_d = texture(normTex, uvs.down).xyz;
    vec3 n_l = texture(normTex, uvs.left).xyz;
    vec3 n_r = texture(normTex, uvs.right).xyz;
    vec3 n_tl = texture(normTex, uvs.top_left).xyz;
    vec3 n_tr = texture(normTex, uvs.top_right).xyz;
    vec3 n_bl = texture(normTex, uvs.bottom_left).xyz;
    vec3 n_br = texture(normTex, uvs.bottom_right).xyz;

    vec3 normalFiniteDifference0 = n_tr - n_bl;
    vec3 normalFiniteDifference1 = n_tl - n_br;
    vec3 normalFiniteDifference2 = n_l - n_r;
    vec3 normalFiniteDifference3 = n_u - n_d;

    float edgeNormal = sqrt(
        dot(normalFiniteDifference0, normalFiniteDifference0) +
        dot(normalFiniteDifference1, normalFiniteDifference1) +
        dot(normalFiniteDifference2, normalFiniteDifference2) +
        dot(normalFiniteDifference3, normalFiniteDifference3)
    );

    return smoothstep(normal_threshold - normal_smoothing, normal_threshold + normal_smoothing, edgeNormal);
}
