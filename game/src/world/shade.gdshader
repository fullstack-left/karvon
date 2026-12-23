shader_type spatial;
render_mode unshaded, depth_draw_never, shadows_disabled, blend_mix;

uniform float power = 0.45;

void fragment() {
	float r = length(UV - 0.5) * 2.0;
	ALBEDO = vec3(0.10, 0.06, 0.05);
	ALPHA = power * smoothstep(1.0, 0.25, r);
}
