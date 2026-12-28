shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_back;

varying vec3 sphere_axis;
void vertex(){
    float longitude=UV.x*TAU;
    float latitude=(UV.y-.5)*PI;
    vec3 unit_sphere=vec3(sin(longitude)*cos(latitude),sin(latitude),cos(longitude)*cos(latitude));
    sphere_axis=normalize(mat3(MODELVIEW_MATRIX)*unit_sphere);
}
void fragment(){
    float falloff=pow(max(dot(sphere_axis,VIEW),0.),7.5);
    ALBEDO=COLOR.rgb*vec3(1.35,1.5,1.27);
    ALPHA=falloff*.49;
}
