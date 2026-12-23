shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled;
// Desert plants: crossed pictures that sway in the wind. The normal points up,
// so a plant is as bright as the sand it stands on.

uniform sampler2D picture : source_color, filter_linear_mipmap, repeat_disable;

varying float tone;

void vertex() {
	UV.x = (UV.x + INSTANCE_CUSTOM.r) * 0.25;
	tone = 0.85 + 0.3 * INSTANCE_CUSTOM.g;
	NORMAL = vec3(0.0, 1.0, 0.0);
	float lean = VERTEX.y * VERTEX.y * (0.5 + 0.5 * step(0.5, INSTANCE_CUSTOM.r));
	VERTEX.x += lean * 0.07 * sin(TIME * 1.7 + INSTANCE_CUSTOM.g * 40.0);
}

void fragment() {
	vec4 c = texture(picture, UV);
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	ALBEDO = c.rgb * tone;
	ALPHA = c.a;
	ALPHA_SCISSOR_THRESHOLD = 0.35;
	ROUGHNESS = 1.0;
}
