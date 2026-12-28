shader_type spatial;
render_mode unshaded, cull_front;
// Brush contour: an inverted hull whose width swells and thins along the body and never drops below a pixel.
uniform vec4 ink : source_color = vec4(.085,.072,.075,1.);
uniform float thickness = .0014;
uniform float min_pixels = .7;
void vertex(){
    float swell = .62+.62*(.5+.5*sin(VERTEX.y*31.+VERTEX.x*17.+3.*sin(VERTEX.y*9.+VERTEX.z*21.)));
    float depth = -(MODELVIEW_MATRIX*vec4(VERTEX,1.)).z;
    float pixel = 2.*depth/(PROJECTION_MATRIX[1][1]*VIEWPORT_SIZE.y);
    float scale = length(MODEL_MATRIX[1].xyz);
    // The sun's shadow map uses an orthographic projection, where the pixel rule would swell into a disc.
    bool shadow = PROJECTION_MATRIX[3][3]>.5;
    VERTEX += NORMAL*(shadow ? 0. : max(thickness*swell,min_pixels*abs(pixel)/scale));
}
void fragment(){
    ALBEDO = ink.rgb;
}
