shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, fog_disabled;
uniform vec2 span;
uniform int kind;
uniform int style;
uniform int quality;
uniform bool quiet;
uniform float detail;
uniform float progress;
uniform float after;
uniform vec3 seal : source_color = vec3(0.72549,0.2902,0.23922);
uniform vec3 paper : source_color = vec3(0.961,0.929,0.839);
uniform vec3 jade : source_color = vec3(0.157,0.518,0.467);
uniform vec3 spring : source_color = vec3(0.447,0.678,0.643);
uniform vec3 soil : source_color = vec3(0.831,0.741,0.545);

float stroke(float dist, float width) {
    return 1.0-smoothstep(width,width+0.014,abs(dist));
}
void fragment(){
    vec2 pos = (UV-0.5)*span;
    float radius = span.x*0.5;
    float radial = length(pos);
    float ratio = radial/radius;
    float angle = atan(pos.x, -pos.y+0.000001);
    float phase = quiet ? 0.45 : progress;
    float opacity = 0.0;
    vec3 tint = seal;
    if(kind < 4){
        float edge = radius-radial;
        float reach = ratio;
        if(kind == 0){
            float gap = detail-abs(angle);
            if(gap < 0.0){discard;}
            if(detail < 3.14159){edge = min(edge,radial*sin(min(gap,1.570796)));}
        } else if(kind == 1){
            edge = min(radius-abs(pos.x),span.y*0.5-abs(pos.y));
            reach = 1.0-UV.y;
        } else if(kind == 3){
            edge = min(edge,radial-detail);
            reach = (radial-detail)/(radius-detail);
        }
        if(edge < 0.0){discard;}
        float hatch = stroke(fract((pos.x+pos.y*0.38)*2.05)-0.5,0.076);
        float border = stroke(edge,0.076);
        float arrow = 0.0;
        if(kind < 2){
            arrow = stroke(abs(pos.x)*0.8-pos.y-(kind==1?span.y*0.29:radius*0.8),0.045)*step(abs(pos.x),0.31);
        }
        opacity = max(max(border,arrow),0.11+0.22*step(reach,progress)+0.4*hatch+0.22*stroke(reach-progress,0.006));
        tint = mix(seal,paper,0.78*max(arrow,stroke(edge-0.084,0.009)));
        if(after >= 0.0){
            float wave = kind==0 && style==1 ? (angle/detail+1.0)*0.5 : reach;
            float crest = stroke(wave-(quiet?0.89:after),0.055);
            if(style==3 && kind==0){crest=max(crest,stroke(wave-(quiet?0.68:after-0.21),0.03));}
            float teeth = pow(abs(cos(angle*(style==3?9.0:6.0))),8.0);
            if(style==2){crest=max(crest,stroke(ratio-0.87+after*0.6,0.04));}
            tint = mix(style==1?soil:(style==2?spring:seal),paper,crest*0.8);
            opacity = (1.0-after)*max(border*0.68,max(crest,teeth*ratio*0.65));
        }
    } else if(kind==4){
        float count = quiet?3.0:(quality==0?3.0:(quality==1?4.0:6.0));
        float rays = abs(fract(angle/6.283185*count+0.43)-0.5);
        opacity = stroke(rays,0.19*(1.0-ratio)+0.025)*step(phase*0.44,ratio)*step(ratio,0.55+0.45*phase)*(1.0-pow(progress,4.0));
        tint = mix(paper,seal,ratio*0.6);
    } else if(kind==5 || kind==6){
        float ring = kind==5?0.86:0.63+0.32*phase;
        float shard = step(0.16,fract(angle*1.90986));
        float rim = stroke(ratio-ring,0.042);
        float inner = stroke(ratio-ring+0.14,0.019)*shard;
        opacity = max(rim,max(inner,0.22*step(ratio,ring)*ratio));
        if(kind==6){opacity *= shard*(1.0-progress*progress);}
        else {opacity *= 1.0-smoothstep(0.9,1.0,progress);}
        tint = mix(jade,mix(spring,paper,kind==6?0.5:0.2),rim);
    } else if(kind==7){
        float arc = abs(fract(angle*0.477465-phase*2.0)-0.5);
        opacity = max(stroke(ratio-0.66,0.028)*0.7,step(arc*4.0+abs(ratio-0.66),0.31));
        tint = soil;
    } else if(kind==8 || kind==9){
        float along = 1.0-UV.y;
        float head = kind==8?1.0:progress;
        float tail = max(0.0,1.0-(head-along)*(kind==8?1.0:3.5));
        float axis = abs(UV.x-0.5)*2.0;
        opacity = step(along,head)*step(axis,tail*0.72)*tail;
        if(kind==8){opacity*=1.0-progress;}
        tint = mix(kind==8?jade:seal,paper,step(axis,tail*0.24));
    } else {
        float flick = sin(angle*11.0+phase*26.0)*0.08;
        float tongues = pow(abs(sin(angle*7.0+phase*12.0)),5.0);
        opacity = max(stroke(ratio-0.83+flick,0.04),0.62*tongues*step(0.3,ratio))*step(ratio,1.0)*(1.0-smoothstep(0.9,1.0,progress));
        tint = mix(seal,soil,tongues*0.62);
    }
    float pressure = 0.5+0.5*sin(angle*5.0+sin(angle*3.0)+radial*3.0);
    float grain = fract(sin(dot(floor(pos*52.0),vec2(41.13,27.71)))*1883.4);
    if(kind<4 && after<0.0){
        float tip = 1.0-smoothstep(0.0,0.052,abs((kind==1?1.0-UV.y:(kind==3?(radial-detail)/(radius-detail):ratio))-progress));
        tint = mix(tint,paper,tip*0.54);
        opacity = max(opacity,tip*0.74);
    }
    tint *= 0.76+0.21*pressure+0.08*grain;
    ALBEDO = tint;
    ALPHA = clamp(opacity,0.0,1.0);
}
