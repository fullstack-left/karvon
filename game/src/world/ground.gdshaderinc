// Sand, clay, steppe, gravel, road, grass and mud (LEVEL 0..2 of Quality).
// One mesh that follows the eye; every point asks the baked maps what it is,
// takes the two strongest materials there and joins them by their relief.

#include "res://src/world/map.gdshaderinc"

// Layers of assets/tabiat/yer_rang.webp: sand, smooth, steppe, clay, gravel, road, grass, mud, yard
#if LEVEL > 0
uniform sampler2DArray skin : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray relief : filter_linear_mipmap_anisotropic, repeat_enable; // shade, slope z, wet, slope x
#else
uniform sampler2DArray skin : source_color, filter_linear_mipmap, repeat_enable;
#endif

uniform vec2 eye; // where the mesh is centred, before it snaps to the grid

const float PATCH = 4.0; // metres of one texture
const vec3 PALE = vec3(0.93, 1.06, 1.17); // red sand into the pale one of Qarnob (linear)

varying vec3 place;
varying vec2 broad; // two slow noises
varying float light_in;

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec2 p = place.xz;
	// UV: size of the cell and where this ring ends. Towards the end its points
	// slide onto the coarser grid of the next ring, so nothing cracks or jumps.
	float cell = UV.x;
	vec2 off = abs(p - eye);
	float melt = clamp((max(off.x, off.y) - UV.y * 0.8 + 8.5) / (UV.y * 0.2), 0.0, 1.0);
	float y = high(p);
	vec2 odd = step(0.25, fract(p / (cell * 2.0) + 0.01)) * cell;
	if (melt > 0.0) {
		y = mix(y, 0.5 * (high(p - odd) + high(p + odd)), melt);
	}
	VERTEX.y += y;
	NORMAL = vec3(0.0, 1.0, 0.0);
	broad = vec2(textureLod(grain, p / 97.0, 0.0).r, textureLod(grain, p.yx / 38.0, 0.0).r);
	light_in = sunlit(p, y) * cloud_shade(p);
	place.y = y;
}

void fragment() {
	vec2 p = place.xz;
	vec4 s = texture(shape, map_uv(p));
	vec4 k = texture(kinds, map_uv(p));
	float far = -VERTEX.z;
	vec2 uv = p / PATCH;
	vec2 dx = dFdx(p); // for the pictures that are only read here and there
	vec2 dy = dFdy(p);
	vec2 rough = broad - 0.5;
#if LEVEL > 0
	float fine = texture(grain, p / 5.3).r - 0.5;
#else
	float fine = rough.y * 0.5;
#endif

	// Slope. At the crest of a dune each side keeps its own one up to the very
	// edge: the maps are too coarse for a knife edge, so it is looked up aside.
	float over = (s.b - 0.5) * 16.0 + fine * 0.8;
	float crest = smoothstep(0.42, 0.62, k.a) * smoothstep(6.0, 3.0, abs(over));
	vec2 aside = WIND * (over > 0.0 ? 1.0 : -1.0) * 5.5 * crest;
	vec2 slope = (s.rg - 0.5) * 1.6;
	if (crest > 0.0) {
		slope = (textureGrad(shape, map_uv(p + aside), vec2(dx.x, -dx.y) / map_size, vec2(dy.x, -dy.y) / map_size).rg - 0.5) * 1.6;
	}
	float steep = length(slope);

	// What lies here
	float w[9];
	float green = k.r + rough.x * 0.05;
	float sand = 1.0 - smoothstep(0.015, 0.10, green);
	float dune = smoothstep(0.08, 0.30, steep) * smoothstep(0.30, 0.16, green);
	sand = max(sand, dune * 0.8 * smoothstep(-0.25, 0.22, rough.y + fine * 0.3));
	float slip = smoothstep(-0.2, 0.6, over) * smoothstep(0.17, 0.30, steep);
	float road_far = abs(s.a - 0.5) * 16.0;
	float road = (1.0 - smoothstep(2.0, 3.8, road_far + fine * 2.4)) * smoothstep(0.50, 0.62, k.b);
	float worn = (k.b - 0.5) * 2.0 - exp(-road_far * road_far / 25.0); // more than the road explains: a yard
	float yard = smoothstep(0.10, 0.34, worn + fine * 0.10);
	float mud = smoothstep(0.42, 0.12, k.b + fine * 0.18);
	float lawn = smoothstep(0.30, 0.62, k.r + rough.x * 0.55 + rough.y * 0.35 + fine * 0.2) * (1.0 - smoothstep(0.2, 0.4, steep));
	float clay = smoothstep(0.36, 0.20, k.g + fine * 0.10);
	float stones = smoothstep(0.62, 0.84, k.g + fine * 0.22);
	float left = 1.0;
	w[5] = road; left -= road;
	w[8] = yard * left; left -= w[8];
	w[4] = stones * left; left -= w[4];
	w[7] = mud * left; left -= w[7];
	w[3] = clay * left; left -= w[3];
	w[6] = lawn * left; left -= w[6];
	w[1] = sand * slip * left;
	w[0] = sand * (1.0 - slip) * left;
	w[2] = (1.0 - sand) * left;

	// The two strongest; what the third would give is taken off both, so the
	// change of a pair is never seen
	int a = 0;
	int b = 1;
	float wa = -1.0;
	float wb = -1.0;
	float wc = 0.0;
	for (int i = 0; i < 9; i++) {
		if (w[i] > wa) {
			wc = wb; wb = wa; b = a;
			wa = w[i]; a = i;
		} else if (w[i] > wb) {
			wc = wb; wb = w[i]; b = i;
		} else {
			wc = max(wc, w[i]);
		}
	}
	wc = max(wc, 0.0);
	wa -= wc;
	wb = max(wb - wc, 0.0);
	vec4 ca = texture(skin, vec3(uv, float(a)));
#if LEVEL > 0
	// The same picture four times bigger and turned: breaks the pattern far away
	mat2 turn = mat2(vec2(0.225, 0.105), vec2(-0.105, 0.225));
	float mid = 0.55 * smoothstep(7.0, 40.0, far);
	ca = mix(ca, texture(skin, vec3(turn * uv, float(a))), mid);
#endif
	float t = wb / max(wa + wb, 1e-4);
	vec4 cb = ca;
	// Most of the land is one material: the second is only read where even its
	// highest grain (1.0) could reach above the first one
	bool two = 3.2 * t > ca.a + 0.15;
	if (two) {
		cb = textureGrad(skin, vec3(uv, float(b)), dx / PATCH, dy / PATCH);
#if LEVEL > 0
		cb = mix(cb, textureGrad(skin, vec3(turn * uv + 0.37, float(b)), turn * dx / PATCH, turn * dy / PATCH), mid);
#endif
		float ha = ca.a + (1.0 - t) * 1.6;
		float hb = cb.a + t * 1.6;
		float top = max(ha, hb) - 0.45;
		ha = max(ha - top, 0.0);
		hb = max(hb - top, 0.0);
		t = hb / (ha + hb);
	} else {
		t = 0.0;
	}
	vec3 color = mix(ca.rgb, cb.rgb, t);
	float lift = mix(ca.a, cb.a, t);

	// Regions, hollows and tops, slow stains
	float sandy = mix(a < 2 ? 1.0 : 0.0, b < 2 ? 1.0 : 0.0, t);
	color *= mix(vec3(1.0), PALE, sandy * smoothstep(0.01, 0.08, k.r));
	color *= mix(vec3(0.80, 0.76, 0.76), vec3(1.06, 1.05, 1.03), smoothstep(0.10, 0.75, k.a));
	color *= 1.0 + rough.x * 0.30 + rough.y * 0.22;
	color = mix(color, color * vec3(1.10, 0.98, 0.84), clamp(rough.y * 1.6, 0.0, 1.0));

	// Mountains: bare rock in slanting beds where it is steep, snow on the highest
	float hill = smoothstep(11.0, 26.0, place.y + rough.x * 9.0) * smoothstep(0.60, 0.80, k.g);
	if (hill > 0.0) {
		float cliff = smoothstep(0.30, 0.62, steep + fine * 0.35 + rough.y * 0.25);
		float beds = 0.5 + 0.5 * sin(place.y * 2.1 + p.x * 0.09 + rough.x * 8.0 + fine * 2.6);
		vec3 rock = mix(vec3(0.155, 0.120, 0.095), vec3(0.42, 0.325, 0.235), beds * 0.7 + 0.5 * fine + 0.15);
		color = mix(color * vec3(0.80, 0.78, 0.74), rock, hill * mix(0.35, 0.95, cliff));
		float snow = smoothstep(47.0, 56.0, place.y + rough.x * 16.0 + fine * 5.0) * (1.0 - 0.7 * smoothstep(0.75, 1.15, steep));
		color = mix(color, vec3(0.80, 0.84, 0.90), snow);
	}

	// Two wheel tracks and the camels' path between them
	float tracks = road * smoothstep(0.55, 0.15, abs(road_far - 0.95 + fine * 0.5));
	float path = road * smoothstep(0.55, 0.1, road_far + fine * 0.4);
	color *= 1.0 - 0.17 * tracks + 0.08 * path;

	vec3 n = normalize(vec3(-slope.x, 1.0, -slope.y));
#if LEVEL > 0
	vec4 r = texture(relief, vec3(uv, float(a)));
	if (two) {
		r = mix(r, textureGrad(relief, vec3(uv, float(b)), dx / PATCH, dy / PATCH), t);
	}
	float keep = 1.35 * (1.0 - 0.75 * smoothstep(25.0, 90.0, far));
	n = normalize(n + vec3((r.a - 0.5) * 2.0, 0.0, (r.g - 0.5) * 2.0) * keep);
	float wet = r.b * smoothstep(0.30, 0.05, k.b);
	color *= 1.0 - 0.30 * wet;
	ROUGHNESS = mix(1.0, 0.35, wet);
	AO = r.r;
#else
	// No relief picture: the lit side of a ripple is its upper side
	color *= 0.80 + 0.40 * mix(lift, 0.5, smoothstep(12.0, 50.0, far));
	ROUGHNESS = 1.0;
#endif
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	ALBEDO = clamp(color, 0.0, 1.0);
}

void light() {
	float lit = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	float here = LIGHT_IS_DIRECTIONAL ? light_in : 1.0;
	DIFFUSE_LIGHT += lit * here * ATTENUATION * LIGHT_COLOR / PI;
#if LEVEL > 0
	vec3 half_way = normalize(LIGHT + VIEW);
	float gloss = 1.0 - ROUGHNESS;
	SPECULAR_LIGHT += pow(max(dot(NORMAL, half_way), 0.0), 40.0) * gloss * lit * here * ATTENUATION * LIGHT_COLOR * 0.5;
#endif
}
