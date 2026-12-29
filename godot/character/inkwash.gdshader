shader_type spatial;
render_mode cull_disabled, ambient_light_disabled, specular_disabled;

// Ink-wash painting. Indices follow Slots.INK: 0 face, 1 skin, 2 hair, 3 cloth, 4 prop.
// Cloth UV: u in [0,10) repeats the hem sheet (R mountains, G gold clouds, B damask), [10,11) is the embroidery
// sheet (R thread; props read G, the carved metal), above that only damask.
uniform float disciple_rim = 0.;
uniform int layer = 3;
uniform vec3 sunshine = vec3(-0.48,0.64,0.58);
uniform vec4 dye_hair : source_color = vec4(0.);
uniform vec4 dye_fabric : source_color = vec4(0.);
uniform vec4 dye_iris : source_color = vec4(0.);
uniform vec4 dye_skin : source_color = vec4(0.);
uniform vec4 dye_gold : source_color = vec4(0.);
uniform sampler2D face_open : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D face_closed : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D mountain : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D bamboo : filter_linear_mipmap_anisotropic, repeat_disable;
uniform float blink : hint_range(0.,1.) = 0.;
uniform float wash_noise : hint_range(0.,1.) = 1.;
uniform vec3 skin_tint = vec3(1.);

varying vec3 pigment;

float hash(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float noise(vec2 p){
    vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);
}
float fbm(vec2 p){ return .55*noise(p)+.3*noise(p*2.13+7.1)+.15*noise(p*4.31+3.7); }

void fragment(){
    vec3 n = normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz);
    float ndl = dot(n,normalize(sunshine));
    float ndv = clamp(dot(NORMAL,VIEW),0.,1.);
    vec3 col = COLOR.rgb;
    vec2 gu = UV*vec2(9.,9.);
    float detail = 1.-smoothstep(.25,1.2,max(fwidth(gu.x),fwidth(gu.y)));
    float brush = .5;
    vec3 shade_tint = vec3(.60,.585,.63);
    float hard = .10;

    if(layer==0){
        col *= skin_tint;
        vec4 open = texture(face_open,UV);
        vec4 shut = texture(face_closed,UV);
        // The lid sweeps down over the painted eye, so a half blink never shows a double image.
        float lid = mix(.395,.52,blink);
        vec4 tex = mix(open,shut,blink<.001 ? 0. : 1.-smoothstep(lid-.004,lid+.004,UV.y));
        col = mix(col,tex.rgb,tex.a);
        shade_tint = vec3(.90,.76,.72);
        hard = .22;
    }else if(layer==1){
        // Hands and neck come from the shared body: keep its shading, use this complexion.
        float value = clamp(COLOR.g/.672,0.,1.);
        col = mix(vec3(.58,.35,.24),vec3(.925,.705,.575),smoothstep(.25,.95,value))*skin_tint;
        shade_tint = vec3(.90,.76,.72);
        hard = .22;
    }else if(layer==2){
        // Dry-brush streaks run with each lock.
        float fine = noise(vec2(UV.x*46.,UV.y*3.2+floor(UV.x*7.)*1.7));
        float broad = noise(vec2(UV.x*15.,UV.y*2.1+4.));
        float near = 1.-smoothstep(.2,1.1,fwidth(UV.x*46.));
        col *= 1.+(.30*(broad-.5)+.34*(fine-.5)*near)*wash_noise;
        shade_tint = vec3(.52,.50,.56);
        brush = broad;
    }else{
        if(layer==3 && dye_fabric.a>0.){
            bool ribbon = col.g>.025 && col.g<.31 && col.r<.16*col.g && abs(col.g-col.b)<.2*col.g;
            bool ivory = col.r>.65 && col.r>col.g && col.g>col.b && col.b>.45;
            bool lapel = col.r>.20 && col.r>col.g && col.b>.74*col.r && abs(UV.x-30.)<.11 && UV.y<3.4;
            bool PhongMask = ribbon || lapel;
            if(PhongMask){
                col = dye_fabric.rgb*(ribbon ? clamp(col.g/.18,.62,1.35) : col.r/.70);
            }else if(ivory){
                col = vec3(.9131,.8469,.6724)*(col.r/.8963);
            }else if(col.r>=.02 && col.r<.05 && abs(col.r-col.g)<.007 && abs(col.b-col.r)<.005){
                col = vec3(.0194,.0331,.0343)*(col.r/.0331);
            }
        }
        brush = fbm(gu*.9);
        float weave = (noise(UV*vec2(210.,34.))+noise(UV*vec2(34.,210.))-1.)*(1.-smoothstep(.25,1.1,fwidth(UV.x*210.)+fwidth(UV.y*210.)));
        col *= 1.+((brush-.5)*.09*detail+weave*.07)*wash_noise;
        vec2 dx=dFdx(UV), dy=dFdy(UV);
        bool sheet = UV.x>9.5 && UV.x<11. && UV.y>=0. && UV.y<=1.;
        if(layer==3){
            // Woven damask in the cloth itself, then ink mountains and gold embroidery on top.
            vec2 weft = UV.x<9.5 ? vec2(UV.x*2.,UV.y*1.2) : UV;
            if(!sheet){
                float d = texture(mountain,weft*1.15).b;
                float dark = 1.-smoothstep(.05,.4,dot(col,vec3(.33)));
                col = mix(col*(1.-.17*d),col+vec3(.028,.026,.026)*d,dark);
            }
            float fold = sin(UV.x*18.85 + brush*.95 + UV.y*.7);
            col *= 1. - .13*pow(.5+.5*fold,3.)*(1.-smoothstep(.12,.48,fwidth(UV.x)))*wash_noise;
            float g = 0.;
            if(UV.x<9.5 && UV.y>0. && UV.y<1.){
                float ink = textureGrad(mountain,vec2(UV.x*.4,UV.y),dx*vec2(.4,1.),dy*vec2(.4,1.)).r;
                col = mix(col,vec3(.16,.16,.18),ink*.44*smoothstep(0.,.06,UV.y));
                g = textureGrad(mountain,UV,dx*.72,dy*.72).g;
            }else if(sheet) g = textureGrad(bamboo,vec2(UV.x-10.,UV.y),dx,dy).r;
            vec3 thread = mix(vec3(.30,.155,.035),vec3(.86,.60,.225),smoothstep(.25,.85,g));
            col = mix(col,thread,smoothstep(.10,.34,g));
        }else if(sheet){
            float g = textureGrad(bamboo,vec2(UV.x-10.,UV.y),dx,dy).g;
            col = mix(mix(vec3(.050,.026,.010),vec3(.50,.29,.085),smoothstep(.10,.55,g)),vec3(1.,.76,.36),smoothstep(.55,.95,g));
        }
    }

    // Three painted tones. The edge of each wash wanders with the brush.
    float wobble = (brush-.5)*(layer<=1 ? .06 : .16)*detail*wash_noise;
    float light = ndl+wobble;
    float mid = smoothstep(-.12-hard,-.12+hard,light);
    float high = smoothstep(.46-hard,.46+hard,light);
    vec3 tone = mix(shade_tint,mix(mix(shade_tint,vec3(1.),.62),vec3(1.05,1.045,1.03),high),mid);
    // Pigment settles where the surface turns away.
    float pool = 1.-smoothstep(.10,.46,ndv+(brush-.5)*.16);
    float pool_amount = layer<=1 ? .16 : (layer==2 ? .10 : .30);
    tone *= 1.-pool*pool_amount;
    float sky = .94+.09*smoothstep(-.5,.8,n.y);
    pigment = col*tone*sky;
    float rim = (1.-smoothstep(.08,.39,ndv))*smoothstep(-.1,.65,n.y);
    pigment += vec3(.062,.049,.027)*rim*(.8+.4*brush)*disciple_rim;
    if(layer==4){
        vec3 h = normalize(normalize(sunshine)+normalize((INV_VIEW_MATRIX*vec4(VIEW,0.)).xyz));
        pigment += col*smoothstep(.55,.75,pow(max(dot(n,h),0.),14.))*.42;
    }
    if(layer==2){
        float band = smoothstep(.52,.68,n.y+.18*(brush-.5))*mid;
        pigment += vec3(.105,.062,.048)*band;
    }
    ALBEDO = vec3(1.);
    EMISSION = pigment*.55;
}

void light(){
    float ndl = dot(NORMAL,LIGHT);
    float cast = smoothstep(.12,.86,ATTENUATION);
    float ramp = smoothstep(-.25,.45,ndl);
    float soft = layer<=1 ? .72 : .3;
    DIFFUSE_LIGHT += pigment*LIGHT_COLOR*.145*mix(soft,1.,ramp)*mix(soft,1.,cast);
}
