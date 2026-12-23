shader_type spatial;
render_mode unshaded, fog_disabled, blend_add, depth_draw_never, cull_disabled, shadows_disabled;
// The moon with its real phase and a soft halo.

uniform float age = 0.5; // 0 new, 0.5 full
uniform float power = 1.0;

void fragment() {
	vec2 p = (UV - 0.5) * 2.0 / 0.42;
	float r = length(p);
	vec3 n = vec3(p, sqrt(max(1.0 - r * r, 0.0)));
	float a = age * 6.2832;
	float lit = smoothstep(-0.05, 0.12, dot(n, vec3(-sin(a), 0.0, -cos(a))));
	float seas = 0.86 + 0.14 * sin(p.x * 5.0 + 1.0) * sin(p.y * 4.0 + p.x * 3.0);
	float disc = smoothstep(1.0, 0.95, r) * (lit * seas + 0.02);
	float halo = 0.16 * (0.5 - 0.5 * cos(a)) * pow(clamp(1.0 - r / 2.38, 0.0, 1.0), 2.0);
	ALBEDO = vec3(1.0, 0.96, 0.86);
	ALPHA = clamp((disc + halo) * power, 0.0, 1.0);
}
