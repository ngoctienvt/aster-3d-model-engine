shader_type spatial;
render_mode cull_disabled, ambient_light_disabled, specular_disabled;
#include "res://character/anime-toon.gdshaderinc"
uniform int layer = 0;
uniform bool anime_style = false;
uniform float shade_shift : hint_range(-1.,.9) = -.09;
uniform float shade_toony : hint_range(0.,1.) = .90;
uniform int fabric_steps : hint_range(1,8) = 3;
uniform vec3 sunshine = vec3(-0.48, 0.64, 0.58);
uniform vec4 iris : source_color = vec4(0.015,0.59,0.51,1.0);
uniform vec4 dye_hair : source_color = vec4(0.0);
uniform vec4 dye_fabric : source_color = vec4(0.0);
uniform vec4 dye_iris : source_color = vec4(0.0);
uniform vec4 dye_skin : source_color = vec4(0.0);
uniform vec4 dye_gold : source_color = vec4(0.0);
varying vec3 pos;
varying vec3 pigment;
varying vec3 base_light;
varying vec3 face_vector;
varying vec3 face_right;

void vertex(){
    pos = vec3(UV2,0.);
    face_vector = normalize(MODELVIEW_MATRIX[2].xyz);
    face_right = normalize(MODELVIEW_MATRIX[0].xyz);
}

vec3 eye_paint(vec2 uv) {
    vec2 p = (uv-.5)*vec2(2.,-2.);
    float r = length(p);
    float a = atan(p.y,p.x);
    vec3 base = mix(vec3(1.,.955,.905),vec3(.48,.34,.43),smoothstep(.25,.87,p.y));
    float t = smoothstep(-1.,.48,p.y);
    vec3 hue = mix(iris.rgb,dye_iris.rgb,dye_iris.a);
    vec3 eye = mix(hue*1.18,vec3(.029,.029,.083),t);
    vec3 rim = vec3(.024,.012,.048);
    eye += hue*(.082*sin(a*52.+r*2.)+.05*sin(a*31.))*smoothstep(.31,.73,r);
    eye = mix(eye,.31+hue,smoothstep(.69,.77,r)*(1.-smoothstep(.77,.87,r))*smoothstep(.21,.81,-p.y));
    eye = mix(eye,rim,smoothstep(.81,.95,r));
    eye = mix(vec3(.029,.011,.049),eye,smoothstep(.36,.41,length(p*vec2(1.13,1.))));
    eye = mix(eye,vec3(.15,.32,.49),smoothstep(.17,.54,p.y)*(1.-smoothstep(.7,.92,r))*.58);
    base = mix(eye,base,smoothstep(.979,1.009,r));
    base = mix(base,vec3(1.),1.-smoothstep(.146,.177,length(p+vec2(.41,-.29))));
    base += vec3(.88,.94,.97)*(1.-smoothstep(.05,.071,length(p-vec2(.39,.16))));
    base += vec3(.93,.75,.44)*(1.-smoothstep(.078,.096,length(p-vec2(.38,-.57))));
    return base;
}

void fragment() {
    vec3 n = normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz);
    vec3 v = normalize((INV_VIEW_MATRIX*vec4(VIEW,0.)).xyz);
    vec3 l = normalize(sunshine);
    float f = max(0.,dot(n,v));
    float d = dot(n,l);
    vec3 color = COLOR.rgb;
    if(layer==2){
        float k = dot(color,vec3(.24,.55,.21));
        vec3 dyed = dye_hair.rgb*pow(k/.76,1.53)+vec3(.026,.013,.057)*k;
        color = mix(color,dyed,dye_hair.a);
    }
    if(layer==0 || layer==8) {
        float peak = max(color.r,max(color.g,color.b));
        float mask = max(smoothstep(.003,.062,min(color.b,color.g)-color.r),
                         smoothstep(.055,.21,color.r-color.g)*(1.-smoothstep(.16,.49,color.g)));
        mask *= 1.-smoothstep(.44,.62,min(color.r,min(color.g,color.b)));
        color = mix(color,dye_fabric.rgb*(peak*2.28)+vec3(.016,.011,.031),mask*dye_fabric.a);
    }
    if(layer==1 || layer==3) {
        // Preserve the original cheek tint, soft shadows and hand-painted gradients.
        vec3 dyed = color * dye_skin.rgb / vec3(1.,.738,.578);
        color = mix(color,dyed,dye_skin.a);
    }
    if(layer==7) color = mix(color,dye_gold.rgb*color.r,dye_gold.a);
    float shade = .69*smoothstep(.11,.161,d)+.31*smoothstep(-.3,.9,d);
    vec3 shadow = vec3(.48,.421,.59);
    float edge = (1.-smoothstep(.04,.32,f))*smoothstep(.05,.68,d);
    if(layer==1){
        shade = .73*smoothstep(-.09,-.014,d)+.27*smoothstep(-.6,1.,d);
        shadow = vec3(.85,.51,.52);
        shade -= smoothstep(.41,.63,UV.y)*.17;
        float nose = (1.-smoothstep(.042,.136,abs(UV.x-.5)))*(1.-smoothstep(.06,.14,abs(UV.y-.29)));
        shade = mix(shade,.951,nose*.88);
    }
    if(layer==2){
        shadow = vec3(.562,.49,.7);
        shade = smoothstep(-.1,.015,d)*.79+.21*smoothstep(-.5,.8,d);
        float band = pos.y+.0025*sin(UV.x*7.0)+.0014*cos(UV.x*12.)+.002*sin(pos.x*19.);
        float depth = smoothstep(.51,.9,f);
        color *= mix(vec3(.78,.73,.92),vec3(1.),depth);
        float flash = 1.-smoothstep(.004,.009,abs(band-1.665+.013*n.x));
        float value = dot(color,vec3(.21,.71,.08));
        float streak = smoothstep(.56,.84,cos(19.*UV.x+.34*sin(UV.x*41.)));
        vec3 gleam = mix(vec3(.082,.048,.094), vec3(.228,.203,.192), smoothstep(.03,.49,value));
        color += gleam*(flash*(.57+.35*depth+.21*streak)+.156*streak*smoothstep(.52,.87,abs(n.y)))*smoothstep(.01,.43,d);
    }
    if(layer==3) {
        shade = smoothstep(-.01,.081,d)*.85+.15*smoothstep(-.4,.85,d);
        shadow = vec3(.83,.515,.545);
    }
    if(layer==10) {
        // Fine guard hairs, filtered at distance. Keep the low-frequency clump shading.
        float grain=UV.x*173.+1.44*sin(UV.y*10.+4.*sin(UV.x*17.));
        float signal=1.-smoothstep(.24,1.31,fwidth(grain));
        float fiber=sin(grain*2.73)+.62*sin(grain*5.7+UV.y*9.)+.43*cos(grain*8.7);
        color*=1.+.017*signal*fiber;
        color+=vec3(.102,.136,.177)*pow(1.-f,2.3)*smoothstep(-.43,.6,d);
        shade=.8*smoothstep(-.45,.65,d)+.2*smoothstep(-.16,.01,d);
        shadow=vec3(.42,.48,.665);
    }
    if(layer>=11) {
        vec2 fabric=UV*vec2(172.,133.);
        vec2 scale=fwidth(fabric);
        vec2 attenuation=vec2(1.)-smoothstep(vec2(.25),vec2(1.),scale);
        float threads=dot(sin(fabric*3.14159),attenuation);
        float edge_glow=pow(1.-f,2.4)*smoothstep(-.35,.63,d);
        color*=1.+.049*threads;
        shade=.34*smoothstep(-.07,.055,d)+.66*smoothstep(-.51,.82,d);
        if(layer==11) color+=vec3(.18,.049,.028)*edge_glow;
        if(layer==12) {
            float oil=pow(max(0.,dot(normalize(l+v),n)),14.);
            color+=vec3(.18,.115,.082)*oil+vec3(.042,.034,.039)*edge_glow;
        }
        if(layer==13) {
            float peak=max(color.b,max(color.g,color.r));
            color=mix(color,dye_fabric.rgb*(peak*4.4)+vec3(.009,.009,.019),.51*dye_fabric.a);
            color+=vec3(.055,.087,.132)*edge_glow;
        }
    }
    if(anime_style && (layer==0 || layer==3 || layer>=11)) {
        float band = mtoonShade(d,1.,1.,shade_shift,shade_toony);
        if(layer==3) {
            float skin_cel = mtoonShade(d,1.,1.,.16,.68);
            float form = smoothstep(-.38,.94,d);
            shade = mix(form,skin_cel,.44);
            shadow = vec3(.69,.47,.58);
        } else {
            float steps = fabricBands(d,1.,.28,.91,max(1,fabric_steps));
            shade = mix(band,steps,.37);
            shadow = vec3(.49,.46,.68);
        }
    }
    vec3 paint = color*mix(shadow,vec3(1.,.981,.995),shade)+vec3(.107,.125,.14)*edge;
    if(layer==4) paint = eye_paint(UV);
    if(layer==5 || layer==6) paint = color;
    if(layer==7) {
        float bounce = abs(n.y-.13*n.x);
        paint = color*mix(vec3(.43,.28,.23),vec3(1.15,1.,.9),smoothstep(.14,.20,bounce));
        paint += vec3(.54,.44,.34)*smoothstep(.62,.71,bounce);
    }
    if(layer==9) {
        float horizon = abs(dot(reflect(-v,n),normalize(vec3(.12,1.,.19))));
        float ribbon = smoothstep(.28,.36,horizon)-smoothstep(.41,.48,horizon);
        paint = color*mix(vec3(.33,.39,.65),vec3(1.15,1.16,1.),smoothstep(.18,.32,horizon));
        paint += vec3(.38,.52,.7)*ribbon+vec3(.34,.48,.65)*pow(1.-f,3.);
    }
    if(layer==8) {
        float glint = pow(max(0.,dot(reflect(-l,n),v)),18.);
        paint = 1.1*color+vec3(.26,.53,.67)*glint;
    }
    if(anime_style && layer==3){
        // Cylindrical form wrap, warm coral SSS terminator band and crisp silhouette rim.
        float contour = pow(1.-clamp(f,0.,1.),1.55);
        float sss = smoothstep(-.10,.20,d)*(1.-smoothstep(.20,.56,d));
        float rim_lit = pow(1.-clamp(f,0.,1.),2.9)*smoothstep(-.05,.68,d);
        vec3 pearl = mix(vec3(.74,.64,.79),vec3(1.,.96,.96),smoothstep(-.32,.84,d));
        color *= pearl;
        paint *= pearl*mix(vec3(1.,.98,.99),vec3(.74,.62,.84),contour*.92);
        paint += color*vec3(1.0,.44,.40)*sss*.24;
        paint += vec3(1.,.88,.88)*rim_lit*.20;
    }
    // Keep a soft fill when a character is previewed outside a lit level.
    pigment = color;
    base_light = paint;
    float sky = smoothstep(-.55,.9,n.y);
    float satin = pow(1.-f,3.8)*smoothstep(-.38,.65,n.y);
    float makeup = (layer==4 || layer==5 || layer==6) ? .92 : .48;
    if(layer==1) makeup=.68;
    if(anime_style && layer==3) makeup=.42;
    if(layer==4) makeup=.615;
    if(layer==8) makeup=.89;
    if(layer==7) makeup=.62;
    vec3 fill = paint*makeup*mix(vec3(.86,.76,.93),vec3(.93,.96,1.054),sky);
    if (layer==0) fill += .058*satin*vec3(.46,.72,.96);
    if (layer==2) fill += .084*satin*vec3(.47,.71,1.);
    EMISSION=fill;
    ALBEDO=vec3(1.);
}

void light() {
    vec3 n = NORMAL;
    float ndl = dot(n,LIGHT);
    float facing = max(dot(n,VIEW),0.);
    float self_shadow = smoothstep(.13,.84,ATTENUATION);
    float ramp = .54*smoothstep(-.021,.107,ndl)+.46*smoothstep(-.34,.87,ndl);
    float rim = pow(1.-facing,3.7)*smoothstep(.13,.66,ndl);
    float amount = .159;
    vec3 light_color = pigment;
    if(layer==1) {
        float azimuth = dot(face_right,LIGHT);
        float front = dot(face_vector,LIGHT);
        vec2 q = vec2((UV.x-.5)*sign(azimuth),UV.y);
        float jaw = 1.-smoothstep(.17,.43,q.y);
        float contour = q.x+.34*front-.095+.047*jaw;
        float nose = 1.-smoothstep(.0,.051,length((q-vec2(-.04,.274))*vec2(1.,.94)));
        float jaw_mask = smoothstep(-.015,.039,contour-.057*nose);
        float bangs = smoothstep(.42,.61,UV.y);
        ramp = mix(.19,1.,jaw_mask)*(1.-.37*bangs);
        self_shadow = mix(.27,1.,self_shadow);
        amount = .128;
        rim *= .48;
    }
    if(layer==3) amount = .152;
    if(layer==2) {
        amount = .183;
        rim *= .89;
        light_color = mix(light_color,base_light,.37);
    }
    if(layer==4 || layer==5 || layer==6 || layer==8) {
        light_color = base_light;
        ramp = .71;
        amount = .061;
        rim = 0.;
    }
    if(layer==4) {
        float lit = smoothstep(-.21,.48,dot(face_vector,LIGHT));
        ramp = lit;
        amount = .109*lit;
        self_shadow = mix(.54,1.,self_shadow);
    }
    if(layer>=10) {
        ramp=.31*smoothstep(-.09,.18,ndl)+.69*smoothstep(-.34,.87,ndl);
        float sheen=pow(max(0.,dot(n,normalize(LIGHT+VIEW))),layer==12 ? 28. : 9.);
        if(layer==10) {
            rim*=1.17;
            light_color+=vec3(.15,.19,.24)*sheen;
        } else if(layer==11) {
            light_color+=vec3(.45,.19,.11)*sheen;
        } else if(layer==12) {
            light_color+=vec3(.47,.34,.22)*sheen;
        }
    }
    if(layer==9) {
        float gleam=pow(max(dot(n,normalize(LIGHT+VIEW)),0.),38.);
        light_color=base_light+vec3(.83,.91,1.)*gleam;
        amount=.175;
    }
    if(layer==7){
        float glint = pow(max(dot(n,normalize(LIGHT+VIEW)),0.),22.);
        light_color = base_light+vec3(.88,.76,.47)*glint;
        amount = .134;
    }
    if(anime_style && LIGHT_IS_DIRECTIONAL) {
        if(layer==0 || layer==3 || layer>=11) {
            float sh = layer==3 ? mix(.24,1.,self_shadow) : mix(.40,1.,self_shadow);
            float lit = mtoonShade(ndl,sh,1.,layer==3 ? .14 : shade_shift,layer==3 ? .68 : shade_toony);
            float steps = fabricBands(ndl,self_shadow,.27,.92,max(1,fabric_steps));
            ramp = mix(lit,steps,layer==3 ? .06 : .39);
            if(layer==3) {
                float sss = smoothstep(-.08,.18,ndl)*(1.-smoothstep(.18,.52,ndl))*self_shadow;
                light_color += pigment*vec3(.96,.42,.38)*sss*.30;
            }
            rim *= layer==3 ? .92 : 1.13;
        }
        if(layer==7 || layer==9) {
            float glint = pow(max(dot(n,normalize(LIGHT+VIEW)),0.),31.);
            vec3 tint = layer==7 ? vec3(1.,.84,.54) : vec3(.78,.92,1.);
            light_color = base_light+tint*(.41*glint+.93*split_specular(glint));
        }
    }
    vec3 painted = light_color*amount*(.13+.87*ramp)+vec3(.14,.167,.189)*rim;
    DIFFUSE_LIGHT += painted*LIGHT_COLOR*mix(.31,1.,self_shadow);
}
