shader_type spatial;
render_mode unshaded, fog_disabled, blend_add, depth_draw_never, cull_disabled, shadows_disabled;
// COLOR.a is the brightness of the star; bright ones are bigger and twinkle.

uniform float power = 1.0;

varying vec4 shine;

void vertex() {
	vec4 seen = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	vec3 way = (MODEL_MATRIX * vec4(VERTEX, 0.0)).xyz;
	float high = way.y / length(way);
	float size = 0.70 + 3.0 * COLOR.a;
	float wink = 1.0 - 0.25 * sin(TIME * (3.0 + fract(VERTEX.x * 91.7) * 4.0) + VERTEX.z * 700.0) * (1.0 - high);
	shine = vec4(COLOR.rgb, (0.35 + 1.5 * COLOR.a) * wink * smoothstep(0.02, 0.22, high) * power);
	POSITION = PROJECTION_MATRIX * (seen + vec4(UV * size, 0.0, 0.0));
}

void fragment() {
	float r = length(UV);
	ALBEDO = shine.rgb;
	ALPHA = clamp(shine.a * (smoothstep(0.55, 0.0, r) + 0.25 * smoothstep(1.0, 0.2, r)), 0.0, 1.0);
}
