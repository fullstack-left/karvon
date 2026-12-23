shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Flames on one card that turns to the camera about the upright axis.

float hash(vec2 p) {
	p = fract(p * vec2(123.34, 345.45));
	p += dot(p, p + 34.345);
	return fract(p.x * p.y);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	vec3 to_eye = CAMERA_POSITION_WORLD - MODEL_MATRIX[3].xyz;
	vec3 side = normalize(vec3(to_eye.z, 0.0, -to_eye.x));
	vec3 world = MODEL_MATRIX[3].xyz + side * VERTEX.x + vec3(0.0, VERTEX.y, 0.0);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(world, 1.0);
}

void fragment() {
	vec2 p = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y);
	float t = TIME * 1.7;
	float sway = (noise(vec2(p.y * 2.5 - t, 3.0)) - 0.5) * 0.7 * p.y;
	float lick = noise(vec2(p.x * 4.0 + sway * 2.0, p.y * 3.2 - t * 1.6)) * 0.6 + noise(vec2(p.x * 9.0, p.y * 7.0 - t * 2.6)) * 0.4;
	float shape = 1.0 - abs(p.x + sway) / mix(0.62, 0.07, pow(p.y, 0.75));
	float body = smoothstep(0.0, 0.75, shape * 1.15 - p.y * 0.45 + (lick - 0.55) * 0.95) * smoothstep(0.0, 0.10, p.y);
	body *= smoothstep(1.0, 0.72, p.y);
	vec3 tint = mix(vec3(0.85, 0.13, 0.02), vec3(1.0, 0.52, 0.10), smoothstep(0.1, 0.6, body));
	tint = mix(tint, vec3(1.0, 0.88, 0.52), smoothstep(0.55, 1.0, body) * (1.0 - p.y * 0.6));
	ALBEDO = tint * body * 1.25;
}
