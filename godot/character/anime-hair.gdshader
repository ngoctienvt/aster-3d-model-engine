shader_type spatial;
render_mode unshaded, cull_disabled;
#include "res://character/anime-hair-light.gdshaderinc"
#include "res://character/anime-rim.gdshaderinc"

uniform vec3 sunshine = vec3(-.48,.64,.58);
uniform vec4 dye_hair : source_color = vec4(0.);
uniform vec4 tip_color : source_color = vec4(0.);
uniform sampler2D band_ramp : filter_linear, repeat_disable;
uniform bool hooded = false;
uniform float sheen : hint_range(0.,2.) = 1.;

float noise_at(float u) {
    float attenuation = 1.-smoothstep(.014,.14,fwidth(u));
    return (texture(band_ramp,vec2(fract(u),.875)).r*2.-1.)*attenuation;
}

vec3 paint_band(vec3 c, float u, float row, vec3 tint, float mask, float amount) {
    float band = max(0.,texture(band_ramp,vec2(u,row)).r*2.-1.-.004);
    float coverage = 1.-smoothstep(.25,.92,fwidth(u));
    return hairBand(c,vec3(.5)+band*.5*tint,mask*coverage,amount,.19);
}

void fragment(){
    vec3 n = normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz);
    vec3 view = normalize((INV_VIEW_MATRIX*vec4(VIEW,0.)).xyz);
    vec3 lamp = sunshine/max(length(sunshine),.0001);
    float d = dot(n,lamp);
    float f = clamp(dot(n,view),0.,1.);
    float grazing = 1.-f;
    float value = dot(COLOR.rgb,vec3(.24,.55,.21));
    vec3 hue = mix(vec3(.047,.036,.085),dye_hair.rgb,dye_hair.a);
    float ends = smoothstep(.46,.98,UV.y)*(1.-smoothstep(1.575,1.675,UV2.y));
    hue = mix(hue,tip_color.rgb,tip_color.a*ends*.84);
    float luma = dot(hue,vec3(.26,.61,.13));
    float mid = smoothstep(.008,.34,luma);
    vec3 base = hue*(.36+1.04*value)+vec3(.008,.006,.024)*value;
    float ridge = 1.-smoothstep(.43,.99,abs(UV.x));
    float phase = UV.x*.205+UV2.x*1.46+.029*sin(UV.y*3.);
    float n0 = noise_at(phase+.193);
    float n1 = noise_at(phase*2.12+.65)-n0;
    vec3 hm = vec3(ridge,value,.65+.35*ridge);
    float sun = hairShade(.5*d,hm,vec3(.13,1.,1.2),vec2(.546,.08));
    float light_mix = .79*sun+.21*smoothstep(-.6,.85,d);
    vec3 shadow = mix(vec3(.48,.43,.61),vec3(.39,.5,.71),mid);
    vec3 c = base*mix(shadow,vec3(1.09,1.,1.03),light_mix);
    c *= .87+.13*ridge+.052*n0+.018*n1;
    float profile = .029*sin(UV2.x*39.+.6)+.021*sin(UV2.x*65.);
    float height = .54+(UV2.y-1.667)*3.73+.22*abs(UV2.x)+.034*n.x+.018*UV.x+profile;
    height += .046*n.y+.018*sin(UV.x*3.+UV.y*4.);
    vec3 u = strandBands(vec2(phase,height),n,view,VIEW_MATRIX,grazing,n0,n1);
    vec3 tint = mix(sqrt(hue+.002)*vec3(.38,.32,.49)+vec3(.021,.027,.041),
                    sqrt(hue)*.41+.138,mid);
    float mask = (.34+.66*ridge)*smoothstep(.08,.59,f)*(.72+.28*value);
    float intensity = sheen*(.19+.81*light_mix);
    float breakup = smoothstep(-.61,.35,n0+.32*n1);
    c = paint_band(c,u.x,.125,tint,mask*(.54+.46*breakup),intensity);
    c = paint_band(c,u.y,.375,tint*1.34,mask*ridge*breakup,intensity);
    c = paint_band(c,u.z,.625,tint*1.24,mask*smoothstep(.26,.65,n1+n0),intensity);
    float streak = smoothstep(.34,.81,n1+n0)*smoothstep(.06,.71,f);
    c += tint*.17*streak*(.21+.79*light_mix)*(.39+.61*ridge);
    // Cool contour on the unlit side. Warm reflected light on the top.
    float edge = (1.-smoothstep(.03,.31,f))*smoothstep(-.32,.55,d)*.55;
    edge += .45*animeRim(grazing,max(d,0.),.4,.54);
    c += mix(vec3(.112,.124,.244),vec3(.46,.51,.61),mid)*edge;
    c += tint*(.12+.22*mid)*smoothstep(.44,.99,n.y)*smoothstep(-.35,.79,d);
    if(hooded){
        // Depth is stored before deformation so that occlusion turns with the head.
        float exposed = smoothstep(.52,.974,COLOR.a);
        float fold = smoothstep(.045,.101,abs(UV2.x));
        float occluded = clamp(1.07*(1.-exposed)+.247*fold+.029*(1.-ridge),0.,1.);
        vec3 tint_shadow = vec3(.047,.072,.265)+vec3(.046,.027,.09)*light_mix;
        c *= mix(vec3(1.),tint_shadow,occluded);
        c += hue*vec3(.078,.101,.125)*smoothstep(.14,.85,exposed)*ridge;
        float interior=1.-smoothstep(.024,.091,abs(UV2.x));
        float cascade=1.-smoothstep(.05,.42,abs(UV.x+UV.y*.5-.37));
        c+=vec3(.1,.21,.28)*cascade*interior*exposed*smoothstep(1.57,1.655,UV2.y);
        c*=mix(vec3(.5,.56,.83),vec3(1.),smoothstep(1.558,1.603,UV2.y));
        float flash = smoothstep(1.574,1.63,UV2.y)*(1.-smoothstep(1.633,1.688,UV2.y));
        c += vec3(.197,.193,.125)*flash*exposed*ridge*light_mix;
        c *= mix(vec3(.34,.54,.98),vec3(1.),smoothstep(.60,.96,1.67-UV2.y+1.-UV.y*.36));
    }
    ALBEDO = c;
}
