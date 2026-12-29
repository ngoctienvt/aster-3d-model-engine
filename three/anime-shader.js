// Three.js adds the vertex attributes, bone textures and morph targets to ShaderMaterial.
export const vertexShader = `
#include <common>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#ifndef USE_UV1
attribute vec2 uv1;
#endif
#ifndef USE_UV2
attribute vec2 uv2;
#endif
#ifndef USE_UV3
attribute vec2 uv3;
#endif
varying vec3 ink, worldNormal, viewRay, bindPoint, strandDir;
varying vec2 st, detail, hairData, hairExtra;
uniform float outline;
uniform bool deckHair;
uniform int layer;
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
    strandDir = vec3(0.,1.,0.);
    if (deckHair && layer==6) {
        vec2 d = 2.*uv1-1.;
        vec3 axis = vec3(d,1.-abs(d.x)-abs(d.y));
        if (axis.z<0.) axis.xy=(1.-abs(d.yx))*mix(vec2(-1.),vec2(1.),step(vec2(0.),d));
        #ifdef USE_SKINNING
            axis = mat3(skinMatrix)*axis;
        #endif
        vec3 wAxis = mat3(modelMatrix)*axis;
        strandDir = dot(wAxis,wAxis) > 1.e-6 ? normalize(wAxis) : vec3(0.,1.,0.);
    }
    viewRay = (isOrthographic ? vec3(0.,0.,1.) : -pos.xyz)*mat3(viewMatrix);
    ink = color.rgb;
    bindPoint = position*100.;
    st = uv;
    detail = uv1;
    hairData = uv2;
    hairExtra = uv3;
    pos.xyz += n*outline;
    gl_Position = projectionMatrix*pos;
}`;

export const fragmentShader = `
#include <common>
varying vec3 ink, worldNormal, viewRay, bindPoint, strandDir;
varying vec2 st, detail, hairData, hairExtra;
uniform mat3 head;
uniform vec3 lamp, hair, iris, trim, tips;
uniform sampler2D faceMap, bangMap, fabricMap, rampMap, strandMap;
uniform float gloss, shine, pattern, almond, irisScale, aperture, mouth, outline, hasBangs;
uniform vec2 gaze, blink;
uniform bool hood, mask, coverage, deckHair, hairMask;
uniform bool portraitFit;
uniform float browWeight, lipShade;
uniform int layer;
uniform int textile;
uniform int hairMatVersion, hmColorMode, hmDebug;
uniform vec3 hmRoot, hmBase, hmTip;
uniform float hmTipStart, hmStrandDetail, hmSpecStrength, hmSpecWidth, hmRimStrength, hmOcclusion, hmTransmission;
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
    if (portraitFit) {
        vec2 uvcm=(st-vec2(.5,.414))*vec2(18.,23.56);
        float side=abs(nose.x), bridge=exp(-pow(abs(side-.48)*2.9,2.)-.38*abs(nose.y-1.));
        float nostril=length(vec2((side-.32)*.52,nose.y+.23-.49*side));
        float fold=exp(-12.*abs(nostril))*smoothstep(.04,.17,side)*(1.-smoothstep(.38,.59,side));
        col*=1.-vec3(.36,.48,.45)*(fold+.12*bridge+.44*browWeight*bridge);
        col+=.10*exp(-11.*length(nose-vec2(.09*sign(local.x),.10)))*light;
        vec2 orbital=vec2((abs(uvcm.x)-3.58)*.44,(uvcm.y-.76)*.88);
        float shade=exp(-dot(orbital,orbital))*(.12+.37*browWeight+.42*lipShade);
        col*=1.-vec3(.54,.81,.73)*shade;
        float cheek=exp(-abs(abs(uvcm.x)-5.7)*.72-abs(uvcm.y+2.7)*.69);
        col*=1.-vec3(.23,.39,.43)*cheek*browWeight;
    } else {
        col *= 1.-vec3(.05,.18,.18)*disk((nose+vec2(.16*sign(local.x),.03))*vec2(1.8,.72),.17);
        col += .225*disk((nose-vec2(.11*sign(local.x),.06))*vec2(.78,1.6),.098)*light;
    }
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
    if (portraitFit) {
        float flecks=sin(43.*a+3.*sin(17.*a)+3.*r)*sin(19.*a-2.*r);
        float gold=exp(-8.*abs(.64-r))*smoothstep(.18,.88,-q.y);
        vec3 body=mix(dark*.53,iris*1.32,1.-smoothstep(-.72,.88,q.y));
        body+=gold*(sqrt(iris)*.85+vec3(.15,.12,.02))*(1.+.71*flecks);
        body*=.83+.32*flecks*smoothstep(.4,.75,r);
        body=mix(dark+iris*.13,body,disk(q,.897));
        body=mix(body,dark*.38,disk(q*vec2(1.21,1.),.316));
        jewel=mix(jewel,body,.91+.09*browWeight);
    }
    float upper=smoothstep(.65,1.,detail.x);
    vec3 c=mix(vec3(1.,.925,.91),jewel,disk(q,1.));
    c*=1.-upper*.47;
    vec2 g=q+look*.22+gaze*.14-(local.xy-vec2(-.4,.6))*.14;
    float sparkle=disk((g-vec2(-.39,.215))*vec2(1.,1.3),.149)+disk(g-vec2(-.18,.34),.051);
    sparkle+=disk(g-vec2(.45,-.45),.074)+.74*disk(g-vec2(.56,-.36),.037);
    c+=vec3(1.,.98,.96)*sparkle*(.61+.84*shine)*(1.-upper)*(1.-.66*browWeight);
    c+=vec3(.20,.21,.39)*disk((g-vec2(.23,.27))*vec2(.88,3.9),.26);
    vec2 uv=((st-.5)*vec2(2.43,-2.61)+vec2(mix(-3.37,3.37,detail.y),9.85))/vec2(18.,23.56);
    return c*(1.-.16*bangs(uv+vec2(.5,0.),local));
}
vec3 cardColorLegacy(vec3 n, vec3 v, float nl, float edge) {
    vec3 axis = dot(strandDir,strandDir) > 1.e-6 ? normalize(strandDir) : vec3(0.,1.,0.);
    vec3 hv = lamp+v;
    vec3 halfRay = dot(hv,hv) > 1.e-6 ? normalize(hv) : n;
    float width = abs(2.*st.x-1.);
    float ridge = 1.-smoothstep(.18,1.,width);
    float aaU = smoothstep(.02,.14,fwidth(st.x));
    float fiber = .5+.34*cos(28.*st.x+1.4*sin(6.*st.y))+.16*cos(61.*st.x-1.1*st.y);
    fiber = mix(fiber,.5,aaU);
    float cel = .74*smoothstep(-.06,.14,nl)+.26*smoothstep(-.55,.85,nl);
    vec3 base = ink*mix(vec3(.42,.41,.62),vec3(1.06,1.03,1.09),cel);
    base *= (.78+.16*ridge+.08*fiber)*(.91+.09*smoothstep(0.,.32,st.y));
    vec3 t1 = normalize(axis+n*(-.14+.12*(fiber-.5)));
    vec3 t2 = normalize(axis+n*(.16+.08*(fiber-.5)));
    float dot1 = abs(dot(t1,halfRay));
    float dot2 = abs(dot(t2,halfRay));
    float aaT = clamp(fwidth(dot1)*1.5,.012,.085);
    float primary = 1.-smoothstep(.032,.132+aaT,dot1);
    float secondary = 1.-smoothstep(.075,.29+aaT,dot2);
    float facing = smoothstep(.08,.62,dot(n,halfRay))*smoothstep(-.12,.22,nl);
    float sheen = (primary*primary*.72+secondary*secondary*.28)*facing*(.34+.66*ridge)*(.56+.44*fiber);
    vec3 glint = mix(sqrt(ink+.004),vec3(.72,.81,1.),.48);
    float rimFront = smoothstep(.32,.82,edge)*(.35+.65*cel);
    float rimBack = smoothstep(.42,.88,edge)*(1.-smoothstep(-.55,.15,nl))*(.45+.55*ridge);
    return base+glint*gloss*(.40*sheen+.095*rimFront+.14*rimBack);
}
vec3 cardColorV1(vec3 n, vec3 v, float nl, float edge) {
    // 1. Safe skinning-aligned strand tangent field
    vec3 axis = dot(strandDir,strandDir) > 1.e-6 ? normalize(strandDir) : vec3(0.,1.,0.);
    if (hmDebug == 1) return .5 + .5*axis;
    bool isScalp = hairData.y < -.5;
    float tipMask = max(0., hairData.y);
    float bakedAO = clamp(hairData.x, 0., 1.);
    float cardPhase = hairExtra.x;
    float thinMask = isScalp ? 0. : clamp(hairExtra.y, 0., 1.);
    if (hmDebug == 2) return vec3(bakedAO);
    if (hmDebug == 3) return vec3(tipMask, thinMask, isScalp ? 1. : 0.);
    if (hmDebug == 4) {
        // Flat unlit geometry-only view (scalp slightly tinted to spot any protruding cap edge)
        vec3 flatCol = isScalp ? vec3(.58, .44, .46) : mix(vec3(.52, .56, .64), vec3(.78, .82, .88), .5 + .5*dot(n, normalize(vec3(.25, .65, .72))));
        return flatCol;
    }

    // 2. Color mode: 0=source (cards), 1=dye, 2=gradient (root->base->tip with per-card tipMask)
    float srcLuma = dot(ink, vec3(.26,.61,.13));
    vec3 albedo = ink;
    if (hmColorMode == 1) {
        albedo = hmBase * clamp(.74 + srcLuma * 2.2, .58, 1.28);
    } else if (hmColorMode == 2) {
        float rootMix = smoothstep(0., .38, st.y);
        vec3 core = mix(hmRoot, hmBase, rootMix);
        // Subtle natural per-card tonal variation preserves layer separation
        float layerTone = .90 + .20 * clamp(srcLuma * 4.5, 0., 1.) + .06 * (cardPhase - .5);
        core *= layerTone;
        float tipLo = clamp(hmTipStart - .16, 0., .96);
        float tipHi = clamp(hmTipStart + .26, tipLo + .04, 1.);
        float tipBlend = smoothstep(tipLo, tipHi, st.y) * tipMask;
        albedo = isScalp ? mix(hmRoot, hmBase, .58) * (.88 + .12*st.y) : mix(core, hmTip * (.94 + .12*cardPhase), tipBlend);
    }

    // 3. Micro-strand detail from deterministic linear texture + multi-scale pixel-footprint smoothing
    // Softens high-frequency fiber slope/shift cleanly by fwidth so bangs stay silky without scratchy streaks.
    vec2 strandUV = vec2(st.x * 1.15 + cardPhase, st.y * .65 + cardPhase * .37);
    vec4 strandTex = texture2D(strandMap, strandUV);
    float fwU = fwidth(st.x);
    float distFade = 1. - smoothstep(.014, .11, fwU);
    float specFade = 1. - smoothstep(.008, .065, fwU);
    float detailAmt = hmStrandDetail * distFade * (isScalp ? .18 : 1.);
    float fiberH = mix(.5, strandTex.r, detailAmt);
    float fiberSlope = (strandTex.g - .5) * 2. * detailAmt;
    float fiberShift = (strandTex.b - .5) * 2. * hmStrandDetail * specFade * (isScalp ? .10 : 1.);
    float fiberAO = mix(1., strandTex.a, detailAmt * .58);

    // Gentle analytical micro-normal across card width for diffuse silkiness without jagged specular facets
    vec3 acrossRaw = cross(axis, n);
    vec3 across = dot(acrossRaw, acrossRaw) > 1.e-6 ? normalize(acrossRaw) : vec3(1.,0.,0.);
    vec3 nMicro = normalize(n + across * (fiberSlope * .115));
    vec3 nSpec = normalize(mix(n, nMicro, .32));
    float nlMicro = dot(nMicro, lamp);

    // 4. Inter-layer ambient occlusion + card-edge ridge + saturated shadow separation
    float width = abs(2.*st.x - 1.);
    float ridge = 1. - smoothstep(.16, 1., width);
    float aoMix = mix(1., bakedAO, hmOcclusion);
    float cel = .72 * smoothstep(-.07, .14, nlMicro) + .28 * smoothstep(-.58, .86, nlMicro);
    float litFactor = cel * (.46 + .54 * aoMix);
    vec3 shadowTint = vec3(.40, .40, .64);
    vec3 litTint = vec3(1.06, 1.04, 1.09);
    vec3 base = albedo * mix(shadowTint, litTint, litFactor);
    base *= (.82 + .13*ridge + .07*(fiberH - .5)) * fiberAO * (.64 + .36*aoMix);

    // 5. Stylized dual-lobe Marschner/Kajiya-Kay anisotropic specular (cohesive silky halo + soft TRT)
    float albedoLuma = dot(albedo, vec3(.2126, .7152, .0722));
    // Luminance-adaptive highlight scaling keeps light/silver hair from clipping while dark hair stays readable
    float brightDamp = mix(1.0, .58, smoothstep(.30, .82, albedoLuma));
    vec3 hv = lamp + v;
    vec3 halfRay = dot(hv, hv) > 1.e-6 ? normalize(hv) : nSpec;
    vec3 t1 = normalize(axis + nSpec * (-.11 + .075 * fiberShift));
    vec3 t2 = normalize(axis + nSpec * (.16 + .055 * fiberShift));
    float d1 = abs(dot(t1, halfRay));
    float d2 = abs(dot(t2, halfRay));
    float aaT = clamp(fwidth(d1) * 1.6, .016, .095);
    float w1 = mix(.062, .195, hmSpecWidth);
    float w2 = mix(.135, .355, hmSpecWidth);
    float primary = 1. - smoothstep(w1 * .26, w1 + aaT, d1);
    float secondary = 1. - smoothstep(w2 * .34, w2 + aaT, d2);
    float specGate = smoothstep(.14, .60, dot(nSpec, halfRay)) * smoothstep(-.16, .22, dot(nSpec, lamp));
    float scalpSuppress = isScalp ? .14 : 1.;
    float lobeR = primary * primary * specGate * (.44 + .56*ridge) * (.82 + .18*fiberH) * aoMix;
    float lobeTRT = secondary * secondary * specGate * (.48 + .52*ridge) * (.48 + .52*aoMix);
    vec3 tintR = mix(sqrt(albedo + .008), vec3(.78, .85, 1.), .42);
    vec3 tintTRT = mix(sqrt(albedo + .008), albedo * 1.95 + vec3(.08, .11, .20), .52);
    vec3 specular = (tintR * lobeR * .50 + tintTRT * lobeTRT * .32) * hmSpecStrength * brightDamp * scalpSuppress;

    // 6. Separate grazing Fresnel rim & thin-tip backlit transmission (strictly opaque, fixed smoothstep order)
    float backFace = 1. - smoothstep(-.55, .15, nl);
    float rimCurve = smoothstep(.34, .84, edge) * (.28 + .72*cel + .58*backFace) * (.45 + .55*ridge);
    vec3 rimCol = mix(sqrt(albedo + .006), vec3(.74, .83, 1.), .44);
    vec3 rim = rimCol * rimCurve * hmRimStrength * .40 * mix(1.0, .68, smoothstep(.35, .85, albedoLuma)) * scalpSuppress;

    float backAlign = pow(max(0., dot(-lamp, v)), 2.2) * (.35 + .65*backFace);
    vec3 transCol = mix(albedo * 2.2, sqrt(albedo + .01), .45);
    vec3 trans = transCol * backAlign * thinMask * (.40 + .60*edge) * hmTransmission * 1.05 * brightDamp;

    // Gentle highlight shoulder prevents harsh RGB clipping on light/silver hair without shifting midtones
    vec3 outCol = max(vec3(0.), base + specular + rim + trans);
    vec3 excess = max(outCol - vec3(.84), vec3(0.));
    outCol = min(outCol, vec3(.84)) + excess / (vec3(1.) + excess * 1.35);
    return outCol;
}
vec3 cardColor(vec3 n, vec3 v, float nl, float edge) {
    if (hairMatVersion == 1) return cardColorV1(n, v, nl, edge);
    return cardColorLegacy(n, v, nl, edge);
}
vec3 hairColor(vec3 n, vec3 v, float nl, float edge) {
    if (deckHair) return cardColor(n,v,nl,edge);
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
float leaf(vec2 p, vec2 axis, float width) {
    float t=dot(p,axis)/dot(axis,axis);
    float d=length(p-t*axis)-width*max(0.,4.*t*(1.-t));
    float aa=max(.024,fwidth(d));
    return (1.-smoothstep(-aa,aa,d))*step(0.,t)*step(t,1.);
}
float sprig(vec2 p) {
    float d=abs(p.x-.18*p.y-.019*p.y*p.y);
    float a=(1.-smoothstep(.06,.12+fwidth(d),d))*step(-8.,p.y)*step(p.y,3.);
    a=max(a,leaf(p,vec2(-2.9,2.1),.47));
    a=max(a,leaf(p,vec2(2.4,2.3),.41));
    a=max(a,leaf(p,vec2(3.7,-.48),.58));
    p+=vec2(.42,3.8);
    a=max(a,leaf(p,vec2(-3.26,.53),.47));
    a=max(a,leaf(p,vec2(-2.39,-3.86),.58));
    return max(a,leaf(p,vec2(2.6,-2.32),.5));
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
    if(layer==14) {
        vec2 p=bindPoint.xy;
        vec2 leafUv=textile==1 ? vec2((p.x+6.65)+.39*(p.y-138.),p.y-138.) : (p-vec2(3.,47.))*.49;
        float mark=sprig(leafUv);
        if(textile==2) mark=max(mark,sprig((p-vec2(-3.,27.))*.48));
        float visible=smoothstep(1.,5.,bindPoint.z)*smoothstep(.19,.37,dot(c,vec3(.25,.63,.12)));
        vec3 dye=textile==1 ? trim*1.29 : vec3(.05,.059,.046);
        c=mix(c,dye,visible*mark*.85);
    }
    if(layer==15) {
        float strand=.71+.28*sin(30.*st.x+2.*st.y);
        return mix(ink,hair,.72)*strand*(.65+.66*smoothstep(-.2,.86,nl))+.024*edge;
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
    if(hairMask) c=layer==6 ? vec3(1.) : vec3(0.);
    else if(outline>.0) c=layer==1 ? vec3(.18,.043,.049) : vec3(.016,.011,.036);
    else if(coverage) c=layer==7 ? vec3(1.,0.,0.) : vec3(0.);
    else if(mask) {
        c=layer==2 ? (detail.y<.5 ? vec3(0.,1.,0.) : vec3(1.,0.,0.)) : vec3(0.);
        if(layer==2 && length((st-.5)*2.*vec2(1.-.17*almond,aperture))<.345*irisScale) c.b=.042;
    }
    else if(layer==1) c=face(n,local,nl,edge);
    else if(layer==2) c=eye(v,local);
    else if(layer==3) c=mix(c,mix(vec3(.017,.008,.036),hair*.29,.33),.47*almond);
    else if(layer==4) c=mix(c,hair*.42,portraitFit?.68-.33*lipShade:.74);
    else if(layer==5) {
        vec3 inside=mix(vec3(.123,.009,.023),vec3(.61,.105,.13),disk((st-vec2(.5,.06))*vec2(1.,1.37),.48));
        inside=mix(inside,vec3(.98,.84,.76),smoothstep(.78,.82,st.y));
        c=mix(c,inside,smoothstep(.1,.45,mouth));
    }
    else if(layer==6) c=hairColor(n,v,nl,edge);
    else if(layer==7) c*=mix(vec3(.76,.52,.55),vec3(1.),smoothstep(-.32,.32,nl));
    else if(layer==16) {
        vec3 key=normalize(lamp+vec3(-.36,.62,-.37));
        float light=dot(n,key);
        float wrap=.22+.78*smoothstep(-.48,1.,light);
        float bounce=.12*max(0.,dot(n,normalize(vec3(.6,-.5,.65))));
        c=ink*(mix(vec3(.20,.205,.276),vec3(1.,.99,.965),wrap)+bounce);
        c+=.057*pow(max(0.,dot(n,normalize(v+key))),23.);
        c+=vec3(.14,.15,.19)*edge;
        c*=1.-.12*smoothstep(140.,150.,bindPoint.y)*smoothstep(.0,.62,n.z);
    }
    else if(layer==12 || layer==13) {
        float middle=1.-abs(st.x*2.-1.);
        c*=mix(vec3(.81,.56,.59),vec3(1.),smoothstep(-.58,.39,nl));
        if(layer==13) {
            float glint=length((st-vec2(.475,.49))*vec2(5.,2.6));
            c+=vec3(.35,.29,.245)*(1.-smoothstep(.06,.54,glint))*(1.-browWeight);
        } else {
            c*=1.-.31*middle*(1.-st.y);
        }
    }
    else if(layer>=8) c=garment(n,v,nl,edge);
    gl_FragColor=vec4(c,1.);
    #include <colorspace_fragment>
}`;
