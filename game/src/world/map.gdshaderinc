// The baked land, the same for the ground and for everything that grows on it.
// World x is east, z is south; the maps are made by scripts/yer.py and
// manba/tabiat/relyef.py, one sample every `map_step` metres.

uniform sampler2D heights : filter_linear, repeat_disable;
uniform sampler2D shape : filter_linear_mipmap, repeat_disable; // slope xz, past the crest, metres from the road
uniform sampler2D kinds : filter_linear_mipmap, repeat_disable; // green, clay..gravel, bank..road, hollow..top
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform vec2 map_start;
uniform vec2 map_size; // metres from the first sample to the last, plus one step
uniform float map_step;
uniform vec3 sun = vec3(0.0, 1.0, 0.0);
uniform float clouds = 0.35; // how much of the sky they cover

const vec2 WIND = vec2(0.80, 0.60);

vec2 map_uv(vec2 p) {
	return (vec2(p.x, -p.y) - map_start + 0.5 * map_step) / map_size;
}

float high(vec2 p) {
	return textureLod(heights, map_uv(p), 0.0).r;
}

// 1 in the light, 0 behind a dune: a walk towards the sun over the heights.
// It is only walked while the sun is low enough to matter: every step is a
// look into the map for every point of the land and of every plant.
float sunlit(vec2 p, float y) {
	float low = smoothstep(0.0, 0.06, sun.y) * smoothstep(0.75, 0.45, sun.y);
	float open = 1.0;
	if (low > 0.0) {
		float climb = max(sun.y, 0.02) / max(length(sun.xz), 0.001);
		vec2 way = normalize(sun.xz + vec2(1e-5));
		for (float far = 7.0; far < 120.0 && open > 0.0; far *= 1.55) {
			float over = high(p + way * far) - (y + 0.25 + far * climb);
			open = min(open, 1.0 - smoothstep(-0.02, 0.06, over / far + 0.02));
		}
	}
	return mix(1.0, open, low);
}

// Shade of the clouds of dome.gdshader, drifting with the wind.
float cloud_shade(vec2 p) {
	float c = textureLod(grain, p / 610.0 - WIND * TIME * 0.006, 1.0).r;
	return 1.0 - 0.38 * smoothstep(1.02 - clouds, 1.18 - clouds, c + 0.18);
}
