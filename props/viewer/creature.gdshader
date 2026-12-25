shader_type spatial;
render_mode ambient_light_disabled;
// Two-tone creature shading: clean lit and shade colours, soft edge, thin rim light.
uniform sampler2D albedo : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D orm : hint_default_white, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float relief : hint_range(0.0, 2.0) = 1.0;
uniform float shine : hint_range(0.0, 1.0) = 0.55;
uniform vec3 shade_tint : source_color = vec3(0.74, 0.76, 0.92);
uniform vec3 warm_tint : source_color = vec3(0.93, 0.74, 0.74);
uniform float edge = 0.05;
uniform float softness = 0.07;
uniform float rim_strength = 0.28;

void fragment() {
	ALBEDO = texture(albedo, UV).rgb;
	NORMAL_MAP = texture(normal_map, UV).rgb;
	NORMAL_MAP_DEPTH = relief;
	ROUGHNESS = texture(orm, UV).g;
	SPECULAR = 0.0;
}

void light() {
	float facing = smoothstep(edge - softness, edge + softness, dot(NORMAL, LIGHT));
	float lit = facing * smoothstep(0.25, 0.75, ATTENUATION);
	if (LIGHT_IS_DIRECTIONAL) {
		float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0) * rim_strength * (0.35 + 0.65 * lit);
		// Orange and red fur shade towards red; blue and cream stay cool.
		float warmth = smoothstep(0.35, 0.75, ALBEDO.r - ALBEDO.b);
		// Wet and hard parts (nose, tongue, teeth, claws) get one small crisp highlight; fur gets none.
		float wet = 1.0 - smoothstep(0.45, 0.70, ROUGHNESS);
		float spark = pow(max(dot(NORMAL, normalize(LIGHT + VIEW)), 0.0), mix(160.0, 24.0, ROUGHNESS));
		SPECULAR_LIGHT += smoothstep(0.35, 0.60, spark) * wet * shine * lit * LIGHT_COLOR / PI;
		DIFFUSE_LIGHT += (mix(mix(shade_tint, warm_tint, warmth), vec3(1.0), lit) + rim) * LIGHT_COLOR / PI;
	} else {
		DIFFUSE_LIGHT += lit * LIGHT_COLOR / PI;
	}
}
