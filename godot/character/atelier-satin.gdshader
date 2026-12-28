shader_type spatial;
render_mode unshaded, cull_disabled;
uniform vec3 sunshine = vec3(-.48,.64,.58);
uniform int layer = 0;
uniform vec4 dye_fabric : source_color = vec4(0.);
uniform vec4 dye_gold : source_color = vec4(0.);
uniform sampler2D brocade : filter_linear_mipmap, repeat_enable;

void fragment(){
    vec3 normal = normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz);
    vec3 lamp = normalize(sunshine);
    vec3 view = normalize((INV_VIEW_MATRIX*vec4(VIEW,0.)).xyz);
    float ndl = dot(normal,lamp);
    float ndv = abs(dot(normal,view));
    float spec = max(0.,dot(normal,normalize(lamp+view)));
    vec3 c = COLOR.rgb;
    if(layer==2){
        vec2 st=UV;
        float radius=length(st*vec2(.95,1.09));
        float line=1.-smoothstep(.0,.39,abs(st.x+.09*sin(st.y*12.)));
        float grain=fract(sin(dot(floor(st*65.),vec2(47.71,31.27)))*3172.76);
        float sparks=smoothstep(.973,.999,grain)*(1.-smoothstep(.005,.036,fwidth(radius)));
        c*=.55+.56*(1.-smoothstep(.25,.91,radius))+.4*line;
        c+=vec3(.17,.58,1.)*(line*.72+sparks)*(1.-smoothstep(.35,.98,st.y));
        c+=vec3(.27,.45,.91)*pow(1.-ndv,3.);
        c+=vec3(.81,.62,.21)*smoothstep(.52,.87,COLOR.r);
    }else{
        float metal=layer==1 ? 1. : 0.;
        if(layer==3){
            vec3 textile=texture(brocade,UV).rgb;
            c+=vec3(.063,.103,.195)*textile.b;
            c=mix(c,vec3(.64,.885,1.),textile.g);
            c=mix(c,vec3(.82,.62,.28),textile.r);
            metal=textile.r;
        }
        float navy=clamp(2.1*(c.b-c.r),0.,1.)*(1.-smoothstep(.18,.56,c.r));
        c=mix(c,dye_fabric.rgb*max(.023,c.b*1.31)+vec3(.004,.009,.026),navy*dye_fabric.a);
        c=mix(c,c.r*dye_gold.rgb,dye_gold.a*metal);
        float lit=.55*smoothstep(.04,.16,ndl)+.45*smoothstep(-.38,1.,ndl);
        float rim=pow(1.-ndv,3.4);
        vec3 shade=vec3(.296,.329,.584);
        c*=mix(shade,vec3(1.03,1.,1.),lit);
        float soft=smoothstep(.74,.96,spec);
        float glint=.2*smoothstep(.944,.967,spec)+.33*smoothstep(.982,.996,spec);
        c+=vec3(.64,.86,1.)*(soft*(.043+.12*metal)+glint*metal)*(.22+.78*COLOR.b);
        if(layer==3){
            float thread=.5+.5*sin((UV.x+.14*UV.y)*823.);
            c*=.917+.043*thread*(1.-smoothstep(.0008,.005,fwidth(UV.x)));
        }
        c+=vec3(.18,.26,.41)*rim*(.21+.61*lit)*(.28+metal+.42*COLOR.b);
        if(!FRONT_FACING && layer!=1){
            c*=vec3(.21,.255,.46);
        }
    }
    ALBEDO=c;
}
