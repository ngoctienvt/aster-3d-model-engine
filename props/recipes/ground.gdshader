shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
uniform sampler2D cells : filter_nearest, repeat_disable;
uniform sampler2D tex_soil : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D tex_courtyard : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D tex_forest : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D tex_fertile : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D tex_field : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D tex_path : source_color, filter_linear_mipmap, repeat_enable;

int terrain(ivec2 pos) {
    return int(round(texelFetch(cells, clamp(pos, ivec2(0), textureSize(cells, 0)-1), 0).r*255.0));
}
vec3 pigment(int kind, vec2 coord, vec2 dx, vec2 dy) {
    if (kind == 0) return textureGrad(tex_soil, coord, dx, dy).rgb;
    if (kind == 1) return textureGrad(tex_courtyard, coord, dx, dy).rgb;
    if (kind == 2) return textureGrad(tex_forest, coord, dx, dy).rgb;
    if (kind == 3) return textureGrad(tex_fertile, coord, dx, dy).rgb;
    if (kind == 4) return textureGrad(tex_field, coord, dx, dy).rgb;
    if (kind == 5) return textureGrad(tex_path, coord, dx, dy).rgb;
    return vec3(0.135,0.30,0.26);
}
float ink_noise(vec2 pos) {
    vec2 base = floor(pos);
    vec2 local = smoothstep(vec2(0.0),vec2(1.0),fract(pos));
    vec4 dots = dot(base,vec2(127.1,311.7)) + vec4(0.0,127.1,311.7,438.8);
    vec4 values = fract(sin(dots)*4375.5453);
    return mix(mix(values.x,values.y,local.x),mix(values.z,values.w,local.x),local.y);
}
void fragment() {
    vec2 cell = UV * vec2(textureSize(cells, 0));
    vec2 coord = cell / 5.7;
    vec2 dx = dFdx(coord), dy = dFdy(coord);
    if (terrain(ivec2(floor(cell))) == 6) discard;
    vec2 wash = vec2(sin(cell.y*3.2+cell.x)+.4*cos(cell.y*13.0),cos(cell.x*3.7-cell.y)+.4*sin(cell.x*11.0));
    float macro_wash = ink_noise(cell*.089) - .5;
    float pool = ink_noise(cell*.317 + 11.73);
    vec2 drift = vec2(macro_wash,pool-.5);
    float brush = ink_noise(cell*vec2(1.47,3.13)+drift*1.6)-.5;
    vec2 sample_at = cell - .5 + .082*wash + .115*drift + .055*brush;
    ivec2 origin = ivec2(floor(sample_at));
    vec2 blend = smoothstep(vec2(.19),vec2(.81),fract(sample_at));
    vec3 color = vec3(0.0);
    float grass = 0.0;
    for (int row=0;row<2;row++) {
        for (int col=0;col<2;col++) {
            int kind = terrain(origin+ivec2(col,row));
            float weight = (col==0?1.0-blend.x:blend.x)*(row==0?1.0-blend.y:blend.y);
            if (weight > 0.0) {
                vec2 pos = coord+.004*wash + drift*(kind == 1 || kind == 4 ? .025 : .23);
                vec3 pigment_a = pigment(kind,pos,dx,dy);
                if (kind != 1 && kind != 4) {
                    vec3 pigment_b = pigment(kind,vec2(-pos.y,pos.x)*1.371+.23*drift,vec2(-dx.y,dx.x)*1.371,vec2(-dy.y,dy.x)*1.371);
                    pigment_a = mix(pigment_a,pigment_b,smoothstep(.08,.92,pool+.24*macro_wash));
                }
                color += pigment_a*weight;
            }
            if (kind==1) grass += weight;
        }
    }
    float blades = smoothstep(.28,.59,ink_noise(cell*vec2(12.7,7.3)+wash));
    ALBEDO = mix(color,vec3(.205,.30,.148),grass*(1.0-grass)*blades*2.1)*(1.0+.21*macro_wash+.085*(pool-.5)+.075*brush);
    ROUGHNESS = 1.0;
}
