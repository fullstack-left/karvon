shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
// Sand, steppe, road and river bank. The mesh is flat: heights come from the
// baked map, so a tile moves to a new place without building anything.

uniform sampler2D heights : filter_linear, repeat_disable;
uniform sampler2D marks : filter_linear, repeat_disable;
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform vec2 map_start;
uniform vec2 map_size; // metres from the first sample to the last, plus one step
uniform float map_step;

uniform vec3 red_sand : source_color = vec3(0.83, 0.61, 0.39); // Qizilqum means "red sand"
uniform vec3 pale_sand : source_color = vec3(0.83, 0.69, 0.48); // Qarnob, dry loess
uniform vec3 grass : source_color = vec3(0.50, 0.50, 0.24);
uniform vec3 trail : source_color = vec3(0.87, 0.76, 0.58);
uniform vec3 mud : source_color = vec3(0.36, 0.29, 0.18);

varying vec3 place;

vec2 map_uv(vec2 p) {
	return (vec2(p.x, -p.y) - map_start + 0.5 * map_step) / map_size;
}

float high(vec2 p) {
	return textureLod(heights, map_uv(p), 0.0).r;
}

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec2 p = place.xz;
	float s = map_step;
	VERTEX.y += high(p);
	NORMAL = normalize(vec3(high(p - vec2(s, 0.0)) - high(p + vec2(s, 0.0)), 2.0 * s,
			high(p - vec2(0.0, s)) - high(p + vec2(0.0, s))));
	place.y = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z;
}

void fragment() {
	vec2 p = place.xz;
	vec4 m = texture(marks, map_uv(p));
	float wide = texture(grain, p / 97.0).r;
	float fine = texture(grain, p / 7.3).r;

	vec3 color = mix(red_sand, pale_sand, smoothstep(0.0, 0.10, m.g + (wide - 0.5) * 0.05));
	color *= mix(vec3(0.66, 0.60, 0.60), vec3(1.0), smoothstep(0.05, 0.50, m.a)); // hollows
	color = mix(color, vec3(1.0, 0.90, 0.72), 0.38 * smoothstep(0.52, 0.95, m.a)); // crests
	color = mix(color, grass, smoothstep(0.25, 0.85, m.g + (wide - 0.5) * 0.7 + (fine - 0.5) * 0.35));
	color = mix(color, mud, m.b * 0.8);
	// The trail: worn sand with a ragged edge
	color = mix(color, trail, 0.85 * smoothstep(0.34, 0.74, m.r + (fine - 0.5) * 0.35));
	color *= 0.78 + 0.24 * wide + 0.20 * fine;

	// Wind ripples close to the camera, only on open sand
	float near = clamp(1.0 + place.y / 45.0, 0.0, 1.0);
	float open = near * (1.0 - smoothstep(0.1, 0.4, max(m.g, max(m.r, m.b))));
	float wave = sin(dot(p, vec2(0.80, 0.60)) * 7.0 + wide * 26.0 + fine * 2.0);
	color *= 1.0 + 0.075 * wave * open;

	ALBEDO = color;
	ROUGHNESS = 1.0;
}
