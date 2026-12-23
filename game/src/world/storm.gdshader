shader_type spatial;
render_mode unshaded, fog_disabled, depth_draw_never, cull_disabled, shadows_disabled;

uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform vec3 dust : source_color = vec3(0.8, 0.6, 0.4);
uniform vec2 tile = vec2(3.0, 5.0);
uniform float strength = 0.0;

void fragment() {
	vec2 p = UV * tile;
	float veil = texture(grain, vec2(p.x * 0.10 + TIME * 0.10, p.y * 0.16 + TIME * 0.01)).r;
	float gust = texture(grain, vec2(p.x * 0.22 + TIME * 0.55, p.y * 0.40 - TIME * 0.03)).r;
	float sand = texture(grain, vec2(p.x * 1.6 + TIME * 2.6, p.y * 5.0 - TIME * 0.25)).r;
	float edge = smoothstep(0.0, 0.3, UV.y) * smoothstep(1.0, 0.7, UV.y);
	ALBEDO = dust * (0.92 + 0.16 * sand);
	ALPHA = strength * edge * clamp(smoothstep(0.30, 0.80, veil) * 0.30 + smoothstep(0.42, 0.85, gust) * 0.22
			+ smoothstep(0.55, 0.80, sand) * 0.30 * gust, 0.0, 0.7);
}
