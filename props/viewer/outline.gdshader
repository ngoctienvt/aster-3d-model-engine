shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled;
// Thin ink line of nearly constant screen width.
uniform vec3 ink : source_color = vec3(0.11, 0.14, 0.24);
uniform float width = 0.0016;

void vertex() {
	float depth = -(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z;
	VERTEX += NORMAL * width * clamp(depth * 0.45, 0.6, 3.0);
}

void fragment() {
	ALBEDO = ink;
}
