shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx, sss_mode_skin;

// Indices follow Slots.PORTRAIT. Facial UV units are centimetres in bind space.
uniform int layer;
uniform vec4 dye_skin : source_color = vec4(0.);
uniform vec4 dye_hair : source_color = vec4(0.);
uniform vec4 dye_iris : source_color = vec4(0.);
uniform vec2 gaze = vec2(0.);
uniform sampler2D complexion : source_color, filter_linear_mipmap, repeat_disable;
uniform float complexion_mix : hint_range(0.,1.) = 0.;
uniform float scatter : hint_range(0.,1.) = .187;
uniform float pores : hint_range(0.,1.) = .43;
uniform float gloss : hint_range(0.,1.) = .48;
varying vec3 right_axis;
varying vec3 up_axis;
varying vec2 iris_uv;
varying vec3 hair_axis;

void vertex() {
    right_axis=normalize(MODELVIEW_MATRIX[0].xyz);
    up_axis=normalize(MODELVIEW_MATRIX[1].xyz);
}

float hash(vec2 p) {
    vec3 a=fract(p.xyx*vec3(.1031,.1030,.0973));
    a+=dot(a,a.yzx+33.33);
    return fract((a.x+a.y)*a.z);
}

float noise2d(vec2 p) {
    vec2 cell=floor(p);
    vec2 t=fract(p);
    t=t*t*(3.-2.*t);
    return mix(mix(hash(cell),hash(cell+vec2(1.,0.)),t.x),
               mix(hash(cell+vec2(0.,1.)),hash(cell+1.),t.x),t.y);
}

float spot(vec2 p, vec2 center, vec2 scale) {
    vec2 d=(p-center)/scale;
    return exp(-dot(d,d));
}

vec3 iris_color(vec2 p, vec3 base) {
    float r=length(p);
    float theta=atan(p.y,p.x);
    float fiber=noise2d(vec2(theta*39.,r*3.))+noise2d(vec2(theta*13.,r*5.))-.94;
    vec3 tint=mix(vec3(.112,.042,.018),dye_iris.rgb,dye_iris.a);
    vec3 iris=tint*(.97+.49*fiber-.53*p.y)+vec3(.027,.009,.002)*spot(vec2(r),vec2(.61),vec2(.21));
    iris=mix(iris,vec3(.007,.004,.003),smoothstep(.72,.987,r));
    iris=mix(vec3(.003,.0016,.0014),iris,smoothstep(.41,.484,r));
    return mix(iris,base,smoothstep(.97,1.035,r));
}

// Shape cavities and their shoulder with the same signal used for surface relief.
float skin_height(vec2 q) {
    float follicle=noise2d(q*16.);
    float recess=smoothstep(.59,.942,follicle);
    return .32*noise2d(q*28.)+.19*noise2d(q*7.1)-recess;
}

vec2 slope(vec2 p) {
    vec2 h=vec2(.012,0.);
    return vec2(skin_height(p-h)-skin_height(p+h),
                skin_height(p-h.yx)-skin_height(p+h.yx));
}

void fragment() {
    vec3 n=normalize(NORMAL);
    vec3 tint=mix(vec3(1.),dye_skin.rgb/vec3(.913,.687,.521),dye_skin.a);
    vec3 c=COLOR.rgb;
    iris_uv=vec2(0.);
    hair_axis=vec3(0.);
    float rough=.59;
    float spec=.31;
    float fill=.235;
    float sss=0.;
    if(layer==0) {
        vec2 uv=vec2((UV.x-.5)*18.,UV.y*23.+150.);
        vec2 p=vec2(abs(uv.x),uv.y);
        float cheek=spot(p,vec2(4.43,157.45),vec2(2.5,1.27));
        float nose=spot(p,vec2(0.,156.13),vec2(1.38,.92));
        float bridge=spot(p,vec2(0.,157.62),vec2(.72,2.28));
        float orbit=spot(p,vec2(3.12,159.82),vec2(2.1,.92));
        float fold=spot(p,vec2(1.47,158.74),vec2(.64,1.73));
        float brow=spot(p,vec2(3.53,161.34),vec2(1.82,.38));
        float pit=spot(p,vec2(.74,155.685),vec2(.33,.133));
        float hairline=smoothstep(162.,166.,p.y);
        float tonal=noise2d(uv*3.1)-.5;
        float grain=noise2d(uv*23.)-.5;
        float speck=noise2d(uv*11.7);
        c*=1.-.102*smoothstep(.77,.96,speck)*(cheek+nose);
        float aa=1.-smoothstep(.052,.143,length(fwidth(uv)));
        c*=tint*(1.+.041*tonal+.112*grain*aa);
        c=mix(c,vec3(.71,.19,.114)*tint,.348*cheek+.205*nose);
        c*=1.-.21*hairline-.135*smoothstep(3.5,7.3,p.x);
        c=mix(c,vec3(.148,.05,.028)*tint,.735*orbit+.43*fold+.41*brow);
        c*=1.-.96*pit-.31*spot(p,vec2(0.,155.46),vec2(1.23,.31));
        c*=1.-.28*spot(p,vec2(0.,152.61),vec2(1.35,.29));
        float t=clamp(p.x/2.08,0.,1.);
        float seam=153.62-.046*exp(-pow(p.x/.26,2.))
                   +.042*exp(-pow(abs(p.x-.79)/.58,2.))-.051*t*t*t;
        float d=p.y-seam;
        float width=1.-t*t;
        float cupid=.547+.197*exp(-pow(abs(p.x-.48)/.34,2.));
        float height=d>0.?cupid*width:.951*pow(width,1.33);
        float lip=(1.-smoothstep(height-.135,height+.115,abs(d)))*smoothstep(0.,.27,width);
        float lower=lip*smoothstep(.015,.24,-d);
        float contact=exp(-d*d/.0034)*smoothstep(0.,.28,width);
        vec2 crease=vec2(uv.x*(1.+.104*d)+.025*sin(uv.x*7.+d*2.3),d);
        float grooves=noise2d(crease*vec2(12.,2.64))-.5;
        vec3 rouge=mix(vec3(.246,.048,.043),vec3(.74,.214,.181),smoothstep(-.08,.29,-d));
        c=mix(c,rouge*tint,lip*.92);
        c*=1.-.37*spot(p,vec2(2.,153.58),vec2(.19,.137));
        if(complexion_mix>0.) {
            vec4 albedo=texture(complexion,UV);
            // Retain live highlights and lip definition even with a projected portrait.
            c=mix(c,albedo.rgb*tint,albedo.a*complexion_mix*(1.-.39*lip));
        }
        c*=1.-.38*contact;
        float philtrum=spot(p,vec2(0.,154.83),vec2(.39,.44));
        c=mix(c,vec3(.731,.407,.283)*tint,.45*philtrum);
        float pad=spot(p,vec2(.26,153.12),vec2(1.19,.365));
        c*=1.+.105*pad;
        c*=1.-.121*spot(p,vec2(.5,153.95),vec2(1.14,.28));
        c*=1.+.109*grooves*lip*aa;
        c*=1.-.105*spot(p,vec2(0.,152.58),vec2(1.01,.23));
        c*=1.-.167*spot(p,vec2(1.98,159.97),vec2(1.23,.47));
        c*=1.-.104*spot(p,vec2(4.46,159.69),vec2(.83,.59));
        float lower_lid=spot(p,vec2(3.18,158.77),vec2(1.46,.247));
        c=mix(c,vec3(.568,.278,.193)*tint,.26*lower_lid);
        float socket=spot(p,vec2(3.42,160.02),vec2(1.88,.527));
        c*=1.-.33*socket;
        float moisture=spot(p,vec2(0.,153.28),vec2(1.19,.285))*lower;
        float pore_area=.71+.32*cheek+.32*nose-.43*orbit;
        float detail=skin_height(uv)*aa*pore_area;
        float blood=(noise2d(uv*1.9)-.5)*.118+.037*tonal;
        c*=1.+(1.-lip)*(.219*pores*detail+vec3(.066,-.51,-.46)*blood);
        c=mix(c,c*vec3(1.028,.927,.922),.65*cheek+.36*nose);
        vec2 micro=slope(uv)*pores*pore_area;
        float furrow=noise2d((crease+vec2(.017,0.))*vec2(12.,2.64))-.5;
        micro=mix(micro,vec2(1.48*(grooves-furrow),.09*grain),lip);
        n=normalize(n+.41*aa*(micro.x*right_axis+micro.y*up_axis));
        rough=clamp(.522-.074*bridge-.061*nose+.041*cheek-.147*moisture
                    +.111*detail+.046*lip*grooves+.149*contact,.319,.72);
        spec=.32+.08*lower;
        sss=scatter*(1.-.72*lip);
        fill=.198;
    } else if(layer==2) {
        vec2 p=(UV-.5)*vec2(2.,-2.);
        vec2 direction=vec2(dot(VIEW,right_axis),dot(VIEW,up_axis));
        iris_uv=p-gaze*.67-direction*.085;
        c=iris_color(iris_uv,c*.985);
        c*=.634-.34*smoothstep(-.68,.63,p.y);
        rough=.155;
        spec=.51;
        fill=.19;
    } else if(layer==1 || layer==3 || layer==4) {
        c*=tint;
        if(layer==1) {
            vec2 q=UV*vec2(25.,16.);
            float aa=1.-smoothstep(.052,.17,length(fwidth(q)));
            c=mix(c,vec3(.711,.456,.335)*tint,.34);
            c*=1.+.052*(noise2d(q*2.1)-.5)+.062*aa*skin_height(q);
            vec2 pore=slope(q)*aa*pores;
            n=normalize(n+.19*(pore.x*right_axis+pore.y*up_axis));
        }
        sss=scatter*.68;
        if(layer==4) c*=vec3(1.07,.98,.97);
        rough=layer==4?.49:.55;
        fill=layer==1?.166:.212;
    } else if(layer>=7) {
        float x=UV.x;
        float y=UV.y;
        float strand=x*19.+.31*sin(y*8.+x*11.)+.08*sin(y*23.);
        float aa=1.-smoothstep(.51,1.81,fwidth(strand));
        float line=noise2d(vec2(strand,y*2.));
        float clumps=noise2d(vec2(x*9.,y*2.));
        if(layer==8) {
            float edge=min(x,1.-x);
            float opacity=smoothstep(.006,.215,edge)*smoothstep(.0,.155,1.-y);
            if(opacity*(.76+.24*line)<.51+.24*aa) discard;
        }
        vec3 hue=mix(vec3(.014,.009,.008),dye_hair.rgb,dye_hair.a);
        c=(hue+.003)*(.56+.94*clumps+aa*(line-.5))*(.62+COLOR.r*6.);
        if(complexion_mix>0.) {
            vec4 strands=texture(complexion,UV2);
            c=mix(c,strands.rgb*(hue+.009)/vec3(.018,.017,.018),strands.a*complexion_mix);
        }
        rough=.427+.22*clumps+.19*(line-.5)*aa;
        spec=.29;
        // Project the interpolated strand direction onto the local tangent plane.
        vec3 flow=up_axis+.24*(clumps-.5)*right_axis;
        vec3 along=flow-n*dot(n,flow);
        hair_axis=along/max(length(along),1.e-5);
        vec3 across=dFdx(VERTEX)*dFdy(UV.y)-dFdy(VERTEX)*dFdx(UV.y);
        n=normalize(n+across/max(length(across),1.e-8)*aa*(line-.5)*.29);
        fill=.33;
    }
    ALBEDO=max(c,vec3(0.));
    NORMAL=n;
    ROUGHNESS=rough;
    SPECULAR=spec*gloss*2.;
    SSS_STRENGTH=sss;
    EMISSION=ALBEDO*fill*vec3(.93,.964,1.);
}

void light() {
    vec3 half_vector=normalize(VIEW+LIGHT);
    float nl=dot(NORMAL,LIGHT);
    float nh=max(dot(NORMAL,half_vector),0.);
    float diffuse=max(nl,0.);
    float shadow=ATTENUATION;
    float specular=0.;
    if(layer==2) {
        vec2 highlight=vec2(dot(half_vector,right_axis),dot(half_vector,up_axis));
        float d=length(iris_uv-highlight*1.14);
        vec2 glint=iris_uv-highlight*1.14;
        float reflection=exp(-d*d*113.)+.043*exp(-d*d*8.);
        reflection+=.32*exp(-246.*dot(glint-vec2(.212,.041),glint-vec2(.212,.041)));
        diffuse=.49+.29*max(nl,0.);
        specular=reflection*.316;
        shadow=mix(.42,1.,shadow);
    } else if(layer>=7) {
        diffuse=.11+.25*max(nl,0.);
        float strand=dot(hair_axis,half_vector);
        float sheen=exp(-31.*pow(abs(strand-.075),2.));
        float reflection=exp(-72.*pow(abs(strand+.14),2.));
        specular=(.003*sheen+.002*reflection+.003*pow(nh,18.))*smoothstep(-.24,.56,nl);
    } else if(layer>=5) {
        diffuse=.42+.29*diffuse;
    } else {
        diffuse=.656*smoothstep(-.49,1.03,nl);
        shadow=mix(.29,1.,shadow);
        float alpha2=max(.011,pow(ROUGHNESS,4.));
        float nv=clamp(dot(NORMAL,VIEW),.03,1.);
        float k=.125*(1.+ROUGHNESS)*(1.+ROUGHNESS);
        float denom=nh*nh*(alpha2-1.)+1.;
        float distribution=alpha2/(PI*denom*denom);
        float visibility=.25/(mix(nv,1.,k)*mix(max(nl,0.),1.,k));
        float fresnel=.049*gloss+(1.-.049*gloss)*pow(1.-clamp(dot(VIEW,half_vector),0.,1.),5.);
        specular=distribution*visibility*fresnel*max(nl,0.);
        if(layer==4) specular+=.012*pow(nh,63.);
    }
    DIFFUSE_LIGHT+=LIGHT_COLOR*diffuse*shadow/PI;
    SPECULAR_LIGHT+=LIGHT_COLOR*specular*shadow;
}

