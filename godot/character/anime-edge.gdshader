shader_type spatial;
render_mode unshaded, cull_front;
#include "res://character/anime-outline.gdshaderinc"
#include "res://character/anime-pixel.gdshaderinc"

uniform vec4 ink : source_color = vec4(.18,.09,.13,1.);
uniform float thickness = .00063;
// Zero selects the original ZaneAtega view-space width.
uniform float width_px : hint_range(0.,4.,.05) = 1.;
uniform vec4 pigment : source_color = vec4(0.);

void vertex() {
    vec3 view_pos = (MODELVIEW_MATRIX*vec4(VERTEX,1.)).xyz;
    vec3 view_normal = MODELVIEW_NORMAL_MATRIX*NORMAL;
    float visible = smoothstep(.02,.23,length(view_normal.xy));
    if (width_px>0.) {
        vec4 clip = PROJECTION_MATRIX*vec4(view_pos,1.);
        vec3 projected = mat3(PROJECTION_MATRIX)*view_normal;
        POSITION = pixelOutline(clip,projected,VIEWPORT_SIZE,width_px*visible);
    } else {
        view_pos.xy += strokeOffset(view_pos,view_normal,1.,1.,thickness,1.,1.,.00019)*visible;
        POSITION = PROJECTION_MATRIX*vec4(view_pos,1.);
    }
}

void fragment() {
    vec3 base = max(pigment.rgb,vec3(.04));
    vec3 tint = burnOutline(base,vec3(.31,.3,.43),1.,.036,.175);
    ALBEDO = mix(ink.rgb,tint,pigment.a*.82);
}
