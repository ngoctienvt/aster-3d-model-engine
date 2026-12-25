shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never;
uniform vec2 left = vec2(-.13,0.);
uniform vec2 right = vec2(.13,0.);
float line(float d,float w){
    return 1.-smoothstep(w*.25,w,abs(d));
}
void fragment() {
    vec2 p = (UV-.5)*2.24;
    float a = atan(p.x,p.y);
    float r = length(p);
    float mask = line(r-.665,.005)+line(r-.642,.002)+line(r-.49,.002)*.43;
    mask += step(.96,cos(a*96.))*step(.621,r)*step(r,.64);
    mask += line(abs(fract(a*1.91+.5)-.5)*.22+abs(r-.58)*.73-.039,.003);
    mask += line(r-.55,.0022);
    vec3 c = vec3(.041,.091,.151)+vec3(.029,.067,.08)*smoothstep(.34,.677,r);
    c += vec3(.52,.35,.156)*mask*.79;
    float s = exp(-dot(p,p)*7.);
    vec2 l = (p-left)*vec2(10.,5.6);
    vec2 b = (p-right)*vec2(10.,5.6);
    float contact = max(exp(-dot(l,l)),exp(-dot(b,b)));
    c *= 1.-s*.56-contact*.37;
    ALBEDO=c;
    ALPHA = 1.-smoothstep(.619,1.,r);
}
