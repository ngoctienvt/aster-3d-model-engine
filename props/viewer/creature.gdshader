shader_type spatial;
render_mode ambient_light_disabled;
// Two-tone creature shading: clean lit and shade colours, soft edge, thin rim light.
uniform sampler2D albedo : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 shade_tint : source_color = vec3(0.74, 0.76, 0.92);
uniform vec3 warm_tint : source_color = vec3(0.93, 0.74, 0.74);
uniform float edge = 0.05;
uniform float softness = 0.07;
uniform float rim_strength = 0.28;

void fragment() {
	ALBEDO = texture(albedo, UV).rgb;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	float facing = smoothstep(edge - softness, edge + softness, dot(NORMAL, LIGHT));
	float lit = facing * smoothstep(0.25, 0.75, ATTENUATION);
	if (LIGHT_IS_DIRECTIONAL) {
		float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0) * rim_strength * (0.35 + 0.65 * lit);
		// Orange and red fur shade towards red; blue and cream stay cool.
		float warmth = smoothstep(0.35, 0.75, ALBEDO.r - ALBEDO.b);
		DIFFUSE_LIGHT += (mix(mix(shade_tint, warm_tint, warmth), vec3(1.0), lit) + rim) * LIGHT_COLOR / PI;
	} else {
		DIFFUSE_LIGHT += lit * LIGHT_COLOR / PI;
	}
}
