shader_type canvas_item;
uniform float pivot = .39;
uniform float ratio = 1.6;
uniform vec4 sky_tint : source_color = vec4(.40,.69,.76,1.);
float hash(vec2 p) {
    return fract(52.982 * fract(dot(p, vec2(.06711056,.00583715))));
}
float noise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = smoothstep(vec2(0.),vec2(1.),fract(p));
    return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+1.),f.x),f.y);
}
float starfield(vec2 q,float grid) {
    vec2 p = q*grid;
    vec2 i = floor(p);
    float a = hash(i*7.);
    vec2 c = fract(p)-vec2(hash(i),hash(i.yx*23.+41.))*.82-.09;
    float r = length(c);
    return (.31+.69*a)*(1.-smoothstep(.002,.012+.042*a*a,r))*step(.67,a);
}
float stroke(float d,float w){
    return (1.-smoothstep(w*.34,w,abs(d)));
}
void fragment() {
    vec2 p = (UV-vec2(pivot,.425))*vec2(ratio,1.);
    float d = length(p);
    vec3 lo = vec3(.046,.077,.138);
    vec3 mid = vec3(.115,.204,.304);
    vec3 sheen = sky_tint.rgb;
    float v = exp(-dot(p*vec2(2.,1.42),p*vec2(2.,1.42)));
    vec2 q = p*5.7;
    float m = noise(q)+noise(q*2.41+.3)*.52+noise(q*5.2)*.25+noise(q*11.)*.14;
    vec3 c = mix(lo,mid,v);
    c += pow(v,1.1)*(.23+.21*m)*sheen;
    c += (.13+.24*m)*sheen*exp(-pow(abs(UV.y-.74),2.)*39.)*v;
    c *= 1.-.59*smoothstep(.73,1.,UV.y);
    // An engraved celestial instrument marks the rotation centre.
    float a = atan(p.x,p.y);
    float ring = stroke(d-.369,.0011)+stroke(d-.376,.00075)+stroke(d-.321,.00083)*.77;
    ring += step(.978,cos(a*96.))*step(.357,d)*step(d,.368);
    ring += step(.996,cos(a*24.))*step(.349,d)*step(d,.392);
    ring += (.21+.63*step(.955,cos(a*12.)))*stroke(d-.416,.00083);
    vec2 jewel = vec2((fract(a*1.909859+.5)-.5)*.22,d-.376);
    ring += stroke(abs(jewel.x)+.59*abs(jewel.y)-.008,.0011);
    c += ring*vec3(.19,.158,.092)*(.57+.34*cos(a*4.))*(1.-smoothstep(.235,.413,p.y));
    c += vec3(.73,.87,1.)*starfield(p,19.)*.59;
    c += vec3(1.,.84,.55)*starfield(p+.28,11.)*.57;
    c += vec3(.14,.108,.073)*pow(max(0.,1.-d*2.8),2.);
    c += (hash(FRAGCOORD.xy)-.5)*.009;
    COLOR=vec4(c,1.);
}
