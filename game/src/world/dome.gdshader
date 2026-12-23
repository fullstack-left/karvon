shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
// The sky: dust at the horizon, clear above, a glow around the sun.

uniform vec3 top : source_color;
uniform vec3 dust : source_color;
uniform vec3 glow : source_color;
uniform vec3 sun = vec3(0.0, 1.0, 0.0);

varying vec3 way;

void vertex() {
	way = VERTEX;
}

void fragment() {
	vec3 d = normalize(way);
	float high = max(d.y, 0.0);
	vec3 color = mix(dust, top, 1.0 - exp(-high * 4.2));
	float near = max(dot(d, sun), 0.0);
	float clear = smoothstep(0.0, 0.06, d.y); // the horizon itself stays plain dust
	color += glow * (0.30 * pow(near, 6.0) + 0.35 * pow(near, 60.0)) * clear;
	color = mix(color, vec3(1.0, 0.97, 0.88), smoothstep(0.99935, 0.99965, dot(d, sun)) * step(0.001, glow.r) * clear);
	ALBEDO = color;
}
