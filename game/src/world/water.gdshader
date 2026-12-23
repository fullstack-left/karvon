shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
// Slow muddy river that mirrors the sky at a low angle. Opaque: see-through
// water costs phones too much.

uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform vec3 deep : source_color = vec3(0.30, 0.33, 0.25);
uniform vec3 light : source_color = vec3(0.47, 0.46, 0.34);

uniform vec3 sky : source_color = vec3(0.66, 0.75, 0.78);

varying vec2 place;

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

void fragment() {
	float a = texture(grain, place / 23.0 + vec2(TIME * 0.010, TIME * 0.006)).r;
	float b = texture(grain, place / 9.0 - vec2(TIME * 0.016, TIME * 0.004)).r;
	float ripple = (a + b) * 0.5 - 0.5;
	float up = clamp(dot(VIEW, NORMAL) + ripple * 0.5, 0.0, 1.0);
	vec3 color = mix(deep, light, smoothstep(-0.12, 0.25, ripple));
	ALBEDO = mix(color, sky, pow(1.0 - up, 3.0) * 0.85);
}
