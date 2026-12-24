shader_type spatial;
render_mode skip_vertex_transform, cull_disabled, diffuse_lambert, specular_disabled, shadows_disabled;
// Grass, wormwood and flowers around the eye. The tufts lie on an endless
// grid; what grows in a square, how big and where, the shader finds out from
// the baked maps, so walking costs the processor nothing.

#include "res://src/world/leaf.gdshaderinc"

uniform sampler2D picture : source_color, filter_linear_mipmap, repeat_disable; // barg.png
uniform float gap = 1.0; // metres between two tufts
uniform vec2 middle; // of the patch
uniform float reach = 24.0;

varying vec3 tone;

vec4 dice(vec2 cell) {
	vec4 q = fract(vec4(cell.xyxy) * vec4(0.1031, 0.1030, 0.0973, 0.1099));
	q += dot(q, q.wzxy + 33.33);
	return fract((q.xxyz + q.yzzw) * q.zywx);
}

void vertex() {
	vec2 cell = floor(MODEL_MATRIX[3].xz / gap + 0.5);
	vec4 r = dice(cell);
	vec4 q = dice(cell + 71.0);
	vec2 p = (cell + (r.xy - 0.5) * 0.95) * gap;
	// Most squares of the desert and of a town are bare. That is found out with as
	// few looks into the maps as possible: this runs for every tuft in every frame.
	float size = 0.0;
	float y = 0.0;
	float wide = 1.0;
	float slow = 0.0;
	vec2 pic = vec2(0.0);
	float edge = smoothstep(reach, reach * 0.72, distance(p, middle));
	if (edge > 0.0) {
		vec4 k = textureLod(kinds, map_uv(p), 0.0);
		float patchy = textureLod(grain, p.yx / 13.0, 0.0).r;
		slow = textureLod(grain, p / 41.0, 0.0).r;

		// Column and row of barg.png, metres, how often
		float often;
		float lawn = smoothstep(0.30, 0.62, k.r + (slow - 0.5) * 0.7);
		if (k.b < 0.40) { // wet bank
			pic = r.z < 0.35 ? vec2(2.0, 1.0) : vec2(2.0, 3.0);
			size = r.z < 0.35 ? 1.5 : 0.7;
			often = smoothstep(0.10, 0.30, k.b) * smoothstep(0.35, 0.60, patchy) * 0.8;
		} else if (lawn > r.w) {
			bool bloom = slow > 0.56 && q.x < 0.16;
			pic = bloom ? vec2(3.0, 3.0) : (q.x > 0.90 ? vec2(3.0, 4.0) : vec2(2.0, 3.0));
			size = bloom ? 0.62 : mix(0.42, 0.85, patchy);
			wide = 1.45;
			often = mix(0.55, 1.0, patchy);
		} else if (k.r > 0.05) { // steppe: wormwood, spring grass, poppies
			bool bloom = slow > 0.60 && q.x < 0.40;
			pic = bloom ? vec2(3.0, 3.0) : (q.x < 0.52 ? vec2(1.0, 3.0) : (q.x < 0.80 ? vec2(3.0, 4.0) : vec2(2.0, 3.0)));
			size = bloom ? 0.50 : (q.x < 0.52 ? 0.62 : 0.42);
			often = mix(0.03, 0.85, smoothstep(0.40, 0.62, patchy * 0.6 + slow * 0.4)) * (1.0 - smoothstep(0.60, 0.80, k.g) * 0.6);
		} else { // dunes: feather grass that holds the sand
			pic = q.x < 0.75 ? vec2(0.0, 3.0) : vec2(3.0, 4.0);
			size = q.x < 0.75 ? 1.0 : 0.5;
			often = 0.32 * smoothstep(0.50, 0.66, slow) * smoothstep(0.35, 0.6, patchy);
			if (often >= q.y) {
				often *= smoothstep(0.36, 0.22, length(textureLod(shape, map_uv(p), 0.0).rg - 0.5) * 1.6);
			}
		}
		if (k.g < 0.34) { // clay: only salt herbs along the edge
			pic = vec2(2.0, 4.0);
			size = 0.55;
			often = smoothstep(0.12, 0.30, k.g) * 0.30;
		}
		often *= 1.0 - smoothstep(0.52, 0.60, k.b);
		size *= mix(0.55, 1.35, r.z * r.z) * step(q.y, often) * edge;
		if (size > 0.0) {
			y = high(p);
			size *= step(-0.75, y); // the river lies at -1
		}
	}

	if (size > 0.0) {
		float a = q.z * TAU;
		vec3 v = VERTEX * vec3(wide, 1.0, wide) * size;
		v.xz = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * v.xz;
		v.xz += sway(p, VERTEX.y * VERTEX.y * size * 0.30);
		vec2 slope = (textureLod(shape, map_uv(p), 0.0).rg - 0.5) * 1.6;
		v.y += dot(v.xz, slope) * (1.0 - VERTEX.y);
		vec3 at = vec3(p.x, y - 0.03 * size, p.y) + v;
		VERTEX = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
		NORMAL = (VIEW_MATRIX * vec4(normalize(vec3(-slope.x, 1.0, -slope.y)), 0.0)).xyz;
		light_in = sunlit(p, y + 0.3) * cloud_shade(p);
		float u = q.w > 0.5 ? UV.x : 1.0 - UV.x;
		tone = vec3(mix(0.50, 0.96, 1.0 - UV.y)) * (0.86 + 0.28 * r.w) * mix(vec3(1.08, 1.0, 0.82), vec3(0.96, 1.0, 0.96), slow);
		UV = (pic + mix(vec2(0.01), vec2(0.99), vec2(u, UV.y))) / vec2(4.0, 5.0);
	} else { // all corners in one point behind the eye
		VERTEX = vec3(0.0, 0.0, 9.0);
		light_in = 0.0;
		tone = vec3(0.0);
	}
}

void fragment() {
	vec4 c = texture(picture, UV);
	if (!FRONT_FACING) {
		NORMAL = -NORMAL; // turned back by the engine: a tuft is lit as the ground under it
	}
	ALBEDO = c.rgb * tone;
	ALPHA = cut(c.a, UV, vec2(2048.0, 2560.0));
	ALPHA_SCISSOR_THRESHOLD = 0.42;
	ROUGHNESS = 1.0;
}
