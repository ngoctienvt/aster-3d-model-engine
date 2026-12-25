shader_type spatial;
render_mode unshaded, cull_front;
uniform vec4 ink : source_color = vec4(.21,.095,.16,1.);
uniform float thickness = .00074;
void vertex(){
    VERTEX += NORMAL*thickness;
}
void fragment(){
    ALBEDO = ink.rgb;
}
