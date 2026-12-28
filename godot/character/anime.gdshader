shader_type spatial;
render_mode unshaded, cull_disabled;
#include "res://character/anime-face-light.gdshaderinc"
#include "res://character/anime-rim.gdshaderinc"

uniform sampler2D face_sdf : filter_linear, repeat_disable;
uniform sampler2D bang_sdf : filter_linear, repeat_disable, hint_default_black;
uniform float fringe_strength : hint_range(0.,1.) = .86;
uniform int layer = 0;
uniform bool hooded = false;
uniform float almond : hint_range(0.,1.) = 0.;
uniform vec3 sunshine = vec3(-.48,.64,.58);
uniform vec4 dye_skin : source_color = vec4(0.);
uniform vec4 dye_iris : source_color = vec4(0.);
uniform vec4 dye_hair : source_color = vec4(0.);
uniform vec2 gaze = vec2(0.);
uniform vec2 closure = vec2(0.);
uniform mat3 head_axes = mat3(1.);
uniform float shadow_feather : hint_range(.005,.15) = .022;
uniform float rim_strength : hint_range(0.,1.) = .34;
varying vec3 local_light;
varying vec3 front_axis;
uniform float aperture = 1.;
uniform float iris_scale : hint_range(.76,1.24) = 1.;
uniform float iris_pattern : hint_range(0.,1.) = 0.;
uniform float catchlight : hint_range(0.,1.) = .5;
varying vec3 right_axis;
varying vec3 up_axis;
void vertex(){
    mat3 basis = mat3(MODEL_MATRIX)*head_axes;
    vec3 lamp = sunshine/max(.0001,length(sunshine));
    right_axis = normalize(basis[0]);
    up_axis = normalize(basis[1]);
    front_axis = normalize(basis[2]);
    local_light = vec3(dot(normalize(basis[0]),lamp),dot(normalize(basis[1]),lamp),dot(front_axis,lamp));
}

uniform float opening = 0.;

float spot(vec2 p, float r) {
    float aa = clamp(fwidth(length(p)),.009,.1);
    return 1.-smoothstep(r-aa,r+aa,length(p));
}

// Keep a round iris behind the lid as it closes. Side belongs to the mesh, not world X.
vec3 iris(vec2 uv, vec2 margin, vec3 view) {
    float shut = mix(closure.y,closure.x,margin.y);
    vec2 look = vec2(dot(view,right_axis),dot(view,up_axis));
    vec2 p = (uv-.5)*vec2(2.,-2.);
    p.y = (p.y+.13)*mix(1.,aperture,.8)-.13;
    p.y = mix(p.y,-.43,shut);
    p -= gaze*vec2(.52,.32);
    p.x *= 1.-.17*almond;
    p /= iris_scale;
    p = eyeParallax(p,view,right_axis,up_axis,-.095*spot(p,1.06));
    float r = length(p);
    float a = atan(p.y,p.x+.00001);
    vec3 hue = mix(vec3(.47,.18,.026),dye_iris.rgb,dye_iris.a);
    vec3 dark = vec3(.016,.007,.025);
    vec3 honey = hue*1.53+vec3(.094,.067,.096);
    float ring = smoothstep(.34,.8,r);
    float rays = (.076*cos(a*37.-r*2.)+.044*sin(a*63.+r))*ring;
    rays *= 1.-smoothstep(.07,.32,fwidth(a));
    rays += iris_pattern*.24*cos(a*12.+r*5.)*ring*(1.-smoothstep(.03,.2,fwidth(a)));
    vec3 c = mix(dark,honey*(.93+rays),1.-smoothstep(-.85,.58,p.y));
    vec3 edge_hue = mix(dark,hue*.67,smoothstep(.31,.93,-p.y));
    c = mix(edge_hue,c,spot(p,.899));
    c += (.2*honey+vec3(.12,.086,.075))*spot((p-vec2(.0,-.63))*vec2(1.,2.31),.54);
    float lower_light = spot(p,.85)*(1.-spot(p,.72))*smoothstep(.38,.81,-p.y);
    c += (hue*.89+vec3(.12,.13,.09))*lower_light;
    c += hue*.42*spot((p-vec2(.0,-.66))*vec2(.79,2.49),.39);
    c = mix(c,dark*.56,spot(p*vec2(1.15+iris_pattern*.33,1.),.345));
    float under = 1.-smoothstep(.61,1.,margin.x);
    c *= .61+.39*under;
    c += vec3(.071,.059,.102)*spot((p-vec2(.02,.29))*vec2(1.,2.62),.68);
    vec3 white = mix(vec3(.43,.31,.37),vec3(1.,.926,.915),smoothstep(.12,.41,under));
    white *= .88+.12*smoothstep(.0,.16,margin.x);
    c = mix(white,c,spot(p,1.));
    vec2 g = p+look*.21+gaze*.12-(local_light.xy-vec2(-.48,.64))*.16;
    c += vec3(.174,.171,.34)*spot((g-vec2(.21,.29))*vec2(.88,3.9),.29);
    float gleam = spot((g-vec2(-.41,.21))*vec2(1.,1.3),.149)+spot(g-vec2(-.18,.34),.051);
    gleam += spot(g-vec2(.40,-.46),.071)+.7*spot(g-vec2(.56,-.38),.034);
    c += vec3(.99,.96,.88)*gleam*under*(.52+.96*catchlight);
    if(almond>.0){
        // Cool light reflected in the lower arc of the iris under a canopy.
        float halo=spot(p,.87)*(1.-spot(p,.673));
        vec3 refract_tint=mix(vec3(.4,.77,1.),hue,.35);
        vec3 original=c;
        c=mix(c,c*vec3(.51,.63,.84),.85);
        c+=halo*vec3(.04,.19,.25)*smoothstep(-.04,.64,-p.y);
        c+=refract_tint*.14*spot(p,.55)*smoothstep(-.91,.44,p.y);
        float star=spot(g*vec2(.97,3.5),.21)+spot(g*vec2(3.5,.97),.21);
        c+=star*vec3(.28,.16,.12);
        c+=vec3(.17,.55,.79)*spot(g+vec2(.52,.27),.081);
        c*=mix(.49,1.,smoothstep(.08,.57,under));
        vec3 smoky=mix(vec3(.062,.015,.133),hue*.46,smoothstep(.0,.72,-p.y));
        float violet=spot(p,.86)*smoothstep(-.65,.19,p.y);
        c=mix(c,smoky,.63*violet);
        c+=vec3(.27,.073,.09)*spot(p*vec2(1.27,.93),.34);
        c+=vec3(.29,.32,.49)*spot(g*vec2(1.62,.94),.132);
        c+=vec3(.14,.19,.38)*spot(p,.84)*smoothstep(.22,.92,-p.y);
        // Triangular points along the lash line are in the moving lid's UVs.
        float t=((uv.x-.5)*2.43*mix(-1.,1.,margin.y)-.16)/2.14;
        float band=margin.x;
        float wedge=abs(fract((t+.72)*3.56)-.5);
        float ink=1.-smoothstep(.02,.08,.657-band+min(.33,wedge*.87));
        float scatter=1.-smoothstep(.07,.22,abs(fract((t-.021)*4.1)-.5));
        ink=max(ink,smoothstep(.81,.92,band+scatter*.093));
        c*=mix(.69,1.,smoothstep(.0,.4,under));
        c=mix(c,vec3(.113,.126,.223),ink);
        c+=vec3(.12,.081,.10)*spot(p,.79)*smoothstep(.47,.88,-p.y);
        c=mix(original,c,almond);
    }
    return c;
}

// Signed distance in bind-space centimetres, shared by every face using the same haircut.
float fringe(vec2 uv, float ndl) {
    vec2 shift = bangDirection(local_light,max(ndl,.1))*vec2(1.47,1.08);
    vec2 sample_uv = uv+shift/vec2(18.,23.56);
    float dist = (texture(bang_sdf,sample_uv).r-.5)*4.;
    float softness = clamp(.068+fwidth(dist),.082,.36);
    float region = smoothstep(.07,.4,uv.y)*(1.-smoothstep(.34,.48,abs(uv.x-.5)));
    return fringe_strength*region*smoothstep(-.31,.48,local_light.z)*smoothstep(-softness,softness,dist);
}

float painted_light(vec2 uv, float ndl, float facing){
    vec3 lamp = sunshine/max(.0001,length(sunshine));
    float band = faceShadow(face_sdf,uv,lamp,right_axis,front_axis,shadow_feather);
    float diffuse = smoothstep(-.62,.85,ndl);
    float sculpt = mix(diffuse,band,.93);
    return mix(diffuse,sculpt,smoothstep(.1,.57,facing));
}

void fragment(){
    vec3 n = normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz);
    float d = dot(n,sunshine/max(.0001,length(sunshine)));
    vec3 c = COLOR.rgb;
    vec3 tone = mix(vec3(1.),dye_skin.rgb/vec3(1.,.753,.624),dye_skin.a);
    if(layer==0){
        float lit = painted_light(UV,d,dot(n,front_axis));
        float back = 1.-smoothstep(-.83,.0,local_light.z);
        vec3 shadow = mix(vec3(.78,.48,.51),vec3(.69,.53,.69),back);
        c *= tone*mix(shadow,vec3(1.02,1.,.99),lit);
        float bang = fringe(UV,d)*smoothstep(.19,.66,dot(n,front_axis));
        c = bangShade(c*mix(vec3(1.),vec3(1.,.87,.88),bang),.83,1.12,bang);
        float facing = 1.-clamp(dot(NORMAL,VIEW),0.,1.);
        float edge = .56*pow(facing,3.)+.44*animeRim(facing,max(d,0.),.48,.57);
        vec3 halo = mix(vec3(1.,.64,.44),vec3(.54,.72,1.),back);
        c += halo*edge*rim_strength*smoothstep(-.16,.62,d);
        vec2 tip = (UV-vec2(.50,.279))*vec2(18.,23.56);
        float side = -sign(local_light.x);
        float underside = spot((tip-vec2(.052*side,-.21))*vec2(.8,1.84),.15);
        float mark = spot(vec2((tip.x-.146*side+tip.y*side*.22)*1.98,tip.y*.71),.172);
        float nose_mask = smoothstep(.18,.93,dot(n,front_axis));
        c *= 1.-vec3(.059,.21,.17)*(mark+.72*underside)*nose_mask;
        c += vec3(.24,.24,.23)*spot((tip-vec2(-.11*side,.093))*vec2(.8,1.41),.094)*lit*nose_mask;

    } else if(layer==1){
        c = iris(UV, UV2, normalize((INV_VIEW_MATRIX*vec4(VIEW,0.)).xyz));
        vec2 rest = (UV-.5)*vec2(2.43,-2.61)+vec2(mix(-3.37,3.37,UV2.y),9.85);
        float shade = fringe(rest/vec2(18.,23.56)+vec2(.5,0.),d);
        c *= mix(vec3(1.),vec3(.84,.76,.84),shade);
        c *= mix(vec3(.74,.69,.84),vec3(1.),smoothstep(-.72,.61,local_light.z));
    } else if(layer==2){
        float tuft=abs(fract(UV.x*7.15+.27)-.5);
        vec3 upper=mix(vec3(.035,.018,.076),vec3(.38,.61,.95),smoothstep(-.15,.11,UV.y-.16*tuft));
        upper=mix(upper,vec3(.147,.203,.38),.7*smoothstep(.13,.2,UV.y));
        vec3 lash=UV.y<.45 ? upper : (UV.y<1.42 ? vec3(.083,.052,.134) : vec3(.105,.13,.257));
        c=mix(c,lash,almond);
    } else if(layer==3){
        c = mix(c,dye_hair.rgb*.50,dye_hair.a*.74);
    } else if(layer==4){
        vec3 inside = mix(vec3(.118,.013,.027),vec3(.73,.156,.155),spot((UV-vec2(.5,.04))*vec2(1.,1.4),.47));
        inside = mix(inside,vec3(.99,.86,.78),smoothstep(.77,.82,UV.y)*spot((UV-vec2(.5,1.))*vec2(1.,.6),.41));
        c = mix(c*mix(vec3(1.),tone,.46),inside,smoothstep(.12,.42,opening));
        vec3 lip=mix(vec3(.063,.021,.035),vec3(.59,.29,.32),spot((UV-.5)*vec2(1.,.3),.189));
        c = mix(c,lip,.95*almond*(1.-smoothstep(.05,.46,opening)));
    } else if(layer==5 || layer==6){
        c *= mix(vec3(1.),tone,.84);
        c *= mix(vec3(.78,.57,.67),vec3(1.),smoothstep(-.7,.39,local_light.z));
        if(layer==6){
            c += (.12+.88*tone)*vec3(.30,.29,.27)*spot((UV-vec2(.43,.48))*vec2(2.,1.),.153);
        }
    }
    if(hooded){
        if(layer==0){
            vec2 pos=(UV-vec2(.5,.42))*vec2(18.,23.56);
            float canopy=.77*smoothstep(-2.07,2.03,pos.y)+.38*smoothstep(2.38,6.8,abs(pos.x));
            c=mix(c,c*vec3(.58,.65,.85)+vec3(.002,.013,.041),canopy);
            float nose=pos.x*sign(-local_light.x);
            float plane=smoothstep(.29,.4,nose)*(1.-smoothstep(.88,1.12,nose));
            plane*=smoothstep(-3.98,-3.46,pos.y+.33*nose)*(1.-smoothstep(-2.8,-1.96,pos.y-.3*nose));
            c*=mix(vec3(1.),vec3(.68,.68,.79),.83*plane*smoothstep(.16,.8,local_light.z));
        }else if(layer==2 || layer==3){
            c=mix(c,dye_hair.rgb*vec3(.26,.26,.39),layer==3 ? .33 : .085);
        }
    }
    ALBEDO = c;
}
