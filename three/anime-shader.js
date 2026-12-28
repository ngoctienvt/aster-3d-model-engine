// Three.js adds the vertex attributes, bone textures and morph targets to ShaderMaterial.
export const vertexShader = `
#include <common>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#ifndef USE_UV1
attribute vec2 uv1;
#endif
varying vec3 ink, worldNormal, viewRay;
varying vec2 st, detail;
uniform float outline;
void main() {
    #include <skinbase_vertex>
    #include <beginnormal_vertex>
    #include <skinnormal_vertex>
    #include <begin_vertex>
    #include <morphtarget_vertex>
    #include <skinning_vertex>
    vec3 n = normalize(normalMatrix*objectNormal);
    worldNormal = n*mat3(viewMatrix);
    vec4 pos = modelViewMatrix*vec4(transformed,1.);
    viewRay = (isOrthographic ? vec3(0.,0.,1.) : -pos.xyz)*mat3(viewMatrix);
    ink = color.rgb;
    st = uv;
    detail = uv1;
    pos.xyz += n*outline;
    gl_Position = projectionMatrix*pos;
}`;

export const fragmentShader = `
#include <common>
varying vec3 ink, worldNormal, viewRay;
varying vec2 st, detail;
uniform mat3 head;
uniform vec3 lamp, hair, iris, trim, tips;
uniform sampler2D faceMap, bangMap, fabricMap, rampMap;
uniform float gloss, shine, pattern, almond, irisScale, aperture, mouth, outline, hasBangs;
uniform vec2 gaze, blink;
uniform bool hood, mask, coverage;
uniform int layer;
float disk(vec2 q, float r) {
    float d = length(q), aa = clamp(fwidth(d),.006,.085);
    return 1.-smoothstep(r-aa,r+aa,d);
}
float bangs(vec2 uv, vec3 local) {
    vec2 offset = vec2(.063*local.x,.045+.036*local.y);
    float d = texture2D(bangMap,uv+offset).r;
    return hasBangs*smoothstep(.46,.54,d)*smoothstep(.06,.4,uv.y)
        *(1.-smoothstep(.32,.48,abs(uv.x-.5)))*smoothstep(-.24,.49,local.z);
}
vec3 face(vec3 n, vec3 local, float nl, float edge) {
    vec2 uv = vec2(local.x<0. ? 1.-st.x : st.x,st.y);
    vec4 sdf = texture2D(faceMap,uv);
    float theta = atan(abs(local.x)+.00001,local.z)*.63661977;
    float line = sdf.r+sdf.a-theta;
    float softness = .016+min(.04,fwidth(line));
    float light = mix(smoothstep(-.48,.78,nl),smoothstep(-softness,softness,line),
                      smoothstep(.13,.64,dot(n,head[2])));
    float fringe = bangs(st,local)*smoothstep(.14,.63,dot(n,head[2]));
    vec3 col = ink*mix(vec3(.78,.50,.59),vec3(1.02,1.,.985),light);
    col *= mix(vec3(1.),vec3(.84,.69,.76),fringe);
    vec2 nose = (st-vec2(.5,.279))*vec2(18.,23.56);
    col *= 1.-vec3(.05,.18,.18)*disk((nose+vec2(.16*sign(local.x),.03))*vec2(1.8,.72),.17);
    col += .225*disk((nose-vec2(.11*sign(local.x),.06))*vec2(.78,1.6),.098)*light;
    if(hood) col*=mix(vec3(1.),vec3(.63,.68,.88),smoothstep(.31,.54,st.y));
    return col+vec3(.29,.22,.25)*edge*smoothstep(-.07,.54,nl);
}
vec3 eye(vec3 v, vec3 local) {
    float close=mix(blink.y,blink.x,detail.y);
    vec2 q=(st-.5)*vec2(2.,-2.);
    q.x*=1.-.17*almond;
    q.y=mix((q.y+.13)*mix(1.,aperture,.8)-.13,-.43,close);
    vec2 look=(v*head).xy;
    q=(q-gaze*vec2(.52,.32))/irisScale+.092*look;
    float r=length(q), a=atan(q.y,q.x+.00001);
    float light=1.-smoothstep(-.83,.46,q.y);
    float rays=(.07*cos(a*37.+r)+pattern*.17*sin(a*13.-r*4.))*smoothstep(.29,.8,r);
    vec3 dark=vec3(.014,.006,.031);
    vec3 jewel=mix(dark,iris*1.65+vec3(.096,.064,.12),light*(.96+rays));
    jewel+=vec3(.083,.054,.144)*disk((q-vec2(.04,.28))*vec2(1.,2.3),.68);
    jewel=mix(dark+iris*.23*light,jewel,disk(q,.9));
    jewel+=light*(iris*.96+vec3(.12,.16,.22))*(disk(q,.84)-disk(q,.73));
    jewel+=.55*(iris+.21)*disk((q+vec2(0.,.62))*vec2(.87,2.39),.45);
    jewel=mix(jewel,dark*.55,disk(q*vec2(1.16+pattern*.23,1.),.344));
    float upper=smoothstep(.65,1.,detail.x);
    vec3 c=mix(vec3(1.,.925,.91),jewel,disk(q,1.));
    c*=1.-upper*.47;
    vec2 g=q+look*.22+gaze*.14-(local.xy-vec2(-.4,.6))*.14;
    float sparkle=disk((g-vec2(-.39,.215))*vec2(1.,1.3),.149)+disk(g-vec2(-.18,.34),.051);
    sparkle+=disk(g-vec2(.45,-.45),.074)+.74*disk(g-vec2(.56,-.36),.037);
    c+=vec3(1.,.98,.96)*sparkle*(.61+.84*shine)*(1.-upper);
    c+=vec3(.20,.21,.39)*disk((g-vec2(.23,.27))*vec2(.88,3.9),.26);
    vec2 uv=((st-.5)*vec2(2.43,-2.61)+vec2(mix(-3.37,3.37,detail.y),9.85))/vec2(18.,23.56);
    return c*(1.-.16*bangs(uv+vec2(.5,0.),local));
}
vec3 hairColor(vec3 n, vec3 v, float nl, float edge) {
    float lower=smoothstep(.42,.98,st.y)*(1.-smoothstep(1.57,1.68,detail.y));
    vec3 base=mix(ink,tips,.76*lower);
    float bright=smoothstep(.07,.68,dot(hair,vec3(.26,.61,.13)));
    float ridge=1.-smoothstep(.45,1.,abs(st.x));
    float plane=nl+.13*ridge-.08;
    float stepLight=.76*smoothstep(.04,.18,plane)+.24*smoothstep(-.4,.9,plane);
    vec3 shadow=mix(vec3(.49,.42,.64),vec3(.44,.52,.78),bright);
    vec3 c=base*mix(shadow,vec3(1.05,1.,1.01),stepLight);
    float phase=st.x*.29+detail.x*3.1+.04*sin(st.y*7.);
    float coverage=1.-smoothstep(.011,.105,fwidth(phase));
    float noise=(texture2D(rampMap,vec2(fract(phase),.875)).r-.5)*coverage;
    float h=detail.y+.016*n.y+.026*v.y+.014*noise+.012*sin(44.*detail.x+.5);
    float band=(h-1.626)*18.;
    float strip=texture2D(rampMap,vec2(clamp(band,0.,1.),.125)).r;
    float pick=texture2D(rampMap,vec2(clamp(band*1.87+.19,0.,1.),.375)).r;
    float sweep=(.61*smoothstep(.54,.96,strip)+.39*smoothstep(.56,.97,pick))*
        (.35+.65*ridge)*smoothstep(.15,.85,dot(n,v))*(1.-smoothstep(.25,.8,fwidth(band)));
    float filament=.69+.28*noise+.22*sin(phase*73.+st.y)*coverage;
    float rim=smoothstep(.44,.69,edge)*smoothstep(-.06,.48,nl);
    c*=(.86+.14*ridge+.061*noise)*(1.-.16*bright);
    c+=mix(sqrt(hair+.001),vec3(.73,.79,1.),.46)*gloss*
        (sweep*filament*(.27+.18*stepLight)+.18*rim+.084*edge*stepLight);
    return c*(hood?.87:1.);
}
vec3 garment(vec3 n, vec3 v, float nl, float edge) {
    vec3 c=ink;
    float metal=layer==9 ? 1. : .0;
    if(layer==10) {
        vec3 brocade=texture2D(fabricMap,st).rgb;
        c+=vec3(.021,.035,.052)*brocade.b;
        c=mix(c,vec3(.54,.82,.99),brocade.g*.69);
        c=mix(c,trim,brocade.r);
        metal=brocade.r;
    }
    float lit=.63*smoothstep(.03,.15,nl)+.37*smoothstep(-.51,1.,nl);
    c*=mix(vec3(.38,.39,.62),vec3(1.04,1.,1.),lit);
    float spec=max(.0,dot(n,normalize(lamp+v+.00001)));
    c+=vec3(.77,.84,1.)*(.052*smoothstep(.74,.96,spec)+metal*(.21*smoothstep(.92,.96,spec)+.47*smoothstep(.98,1.,spec)));
    c+=vec3(.11,.16,.31)*edge*(.26+lit)*(.39+metal);
    if(layer==11) c+=ink*.54+vec3(.12,.39,.67)*edge;
    return c;
}
void main() {
    vec3 n=normalize(worldNormal),v=normalize(viewRay),local=lamp*head;
    float nl=dot(n,lamp),edge=pow(1.-clamp(abs(dot(n,v)),0.,1.),3.);
    vec3 c=ink;
    if(outline>.0) c=layer==1 ? vec3(.18,.043,.049) : vec3(.016,.011,.036);
    else if(coverage) c=layer==7 ? vec3(1.,0.,0.) : vec3(0.);
    else if(mask) {
        c=layer==2 ? (detail.y<.5 ? vec3(0.,1.,0.) : vec3(1.,0.,0.)) : vec3(0.);
        if(layer==2 && length((st-.5)*2.*vec2(1.-.17*almond,aperture))<.345*irisScale) c.b=.042;
    }
    else if(layer==1) c=face(n,local,nl,edge);
    else if(layer==2) c=eye(v,local);
    else if(layer==3) c=mix(c,mix(vec3(.017,.008,.036),hair*.29,.33),.47*almond);
    else if(layer==4) c=mix(c,hair*.42,.74);
    else if(layer==5) {
        vec3 inside=mix(vec3(.123,.009,.023),vec3(.61,.105,.13),disk((st-vec2(.5,.06))*vec2(1.,1.37),.48));
        inside=mix(inside,vec3(.98,.84,.76),smoothstep(.78,.82,st.y));
        c=mix(c,inside,smoothstep(.1,.45,mouth));
    }
    else if(layer==6) c=hairColor(n,v,nl,edge);
    else if(layer==7) c*=mix(vec3(.76,.52,.55),vec3(1.),smoothstep(-.32,.32,nl));
    else if(layer>=8) c=garment(n,v,nl,edge);
    gl_FragColor=vec4(c,1.);
    #include <colorspace_fragment>
}`;
