shader_type spatial;
render_mode specular_disabled;
uniform sampler2D paint : source_color, filter_linear_mipmap;
uniform sampler2D relief : hint_normal, filter_linear_mipmap;
uniform sampler2D pigment : filter_linear_mipmap;
uniform float aura = 0.0;
uniform vec3 sun_color : source_color = vec3(1.0,0.77,0.36);
void fragment(){
    vec3 mask = texture(pigment,UV).rgb;
    float edge = 1.0-max(0.0,dot(NORMAL,VIEW));
    ALBEDO = texture(paint,UV).rgb * mix(1.0,0.52,smoothstep(0.76,1.0,edge));
    AO = mask.r;
    ROUGHNESS = mask.g;
    NORMAL_MAP = texture(relief,UV).rgb;
    EMISSION = mask.b*sun_color + pow(edge,3.0)*vec3(0.15,0.095,0.055)*aura;
}
void light(){
    float shade = dot(NORMAL,LIGHT);
    float wash = 0.22 + 0.26*smoothstep(-0.3,0.03,shade) + 0.34*smoothstep(0.16,0.53,shade) + 0.18*smoothstep(0.67,0.96,shade);
    DIFFUSE_LIGHT += wash*LIGHT_COLOR*ATTENUATION/PI;
}
