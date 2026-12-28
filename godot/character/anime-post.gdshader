shader_type spatial;
render_mode unshaded, fog_disabled, cull_disabled, blend_mix, depth_draw_never, depth_test_disabled;

// Optional camera pass for Forward+. The base character never requires screen buffers.
uniform sampler2D scene_depth : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D scene_normals : hint_normal_roughness_texture, filter_linear, repeat_disable;
uniform vec4 ink : source_color = vec4(.106,.059,.137,.51);
uniform float width_px : hint_range(.55,3.,.05) = 1.;
uniform float depth_threshold : hint_range(.001,.20) = .037;
uniform float normal_threshold : hint_range(.1,1.5) = .80;
uniform float normal_smoothing : hint_range(.01,.5) = .16;
uniform float fade_distance : hint_range(1.,100.) = 14.;
#include "res://character/anime-neighbors.gdshaderinc"

void vertex(){
    // Godot 4.3+ uses reverse Z. Keep the camera quad on the near plane.
    POSITION=vec4(VERTEX.xy,1.,1.);
}

void fragment(){
    UVNeighbors neighbors = getNeighbors(SCREEN_UV,width_px,1./VIEWPORT_SIZE);
    NeighborDepthSamples z = getLinearDepthSamples(neighbors,scene_depth,INV_PROJECTION_MATRIX);
    float dist = max(z.c_d,.01);
    float sum = z.u_d+z.l_d+z.r_d+z.d_d+z.tl_d+z.tr_d+z.bl_d+z.br_d;
    float depth = max(0.,sum-8.*z.c_d)/dist;
    float silhouette = smoothstep(depth_threshold,depth_threshold*1.33,depth);
    float crease = detectEdgesNormal(neighbors,scene_normals);
    float fade = 1.-smoothstep(.38*fade_distance,fade_distance,dist);
    ALBEDO=ink.rgb;
    ALPHA=ink.a*fade*max(silhouette,.68*crease);
}
