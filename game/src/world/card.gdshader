shader_type spatial;
render_mode skip_vertex_transform, cull_disabled, diffuse_lambert, specular_disabled, shadows_disabled;
// The same bushes and trees far away: one picture each (karta.png) that turns
// to the eye. Close by, where the real meshes stand, a card folds itself away.

#include "res://src/world/leaf.gdshaderinc"

uniform sampler2D picture : source_color, filter_linear_mipmap, repeat_disable;
uniform vec2 near_eye; // where the meshes were last set out from
uniform float near_bush = 30.0;
uniform float near_tree = 45.0;

varying vec3 tone;

void vertex() {
	vec3 root = MODEL_MATRIX[3].xyz;
	float size = length(MODEL_MATRIX[1].xyz);
	vec2 to_eye = CAMERA_POSITION_WORLD.xz - root.xz;
	float reach = INSTANCE_CUSTOM.r > 7.5 / 13.0 ? near_tree : near_bush;
	float fold = step(reach, distance(root.xz, near_eye));
	vec2 side = normalize(vec2(to_eye.y, -to_eye.x) + 1e-4);
	float left = VERTEX.x * size * fold;
	float bulge = VERTEX.x * 1.6;
	vec2 blow = sway(root.xz, VERTEX.y * VERTEX.y * size * 0.03);
	vec3 at = root + vec3(side.x * left + blow.x, VERTEX.y * size * fold, side.y * left + blow.y);
	VERTEX = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
	// Column and row of karta.png: two views of every kind, either may be mirrored
	float cell = floor(INSTANCE_CUSTOM.r * 13.0 + 0.5) * 2.0 + step(0.5, INSTANCE_CUSTOM.b);
	float u = INSTANCE_CUSTOM.g > 0.5 ? UV.x : 1.0 - UV.x;
	UV = (vec2(mod(cell, 8.0), floor(cell / 8.0)) + mix(vec2(0.012), vec2(0.988), vec2(u, UV.y))) / vec2(8.0, 4.0);
	// Rounded, as the crown is
	vec3 front = vec3(to_eye.x, 0.0, to_eye.y) / max(length(to_eye), 0.1);
	vec3 n = normalize(front * 0.35 + vec3(side.x, 0.0, side.y) * bulge + vec3(0.0, 0.75, 0.0));
	NORMAL = (VIEW_MATRIX * vec4(n, 0.0)).xyz;
	light_in = sunlit(root.xz, root.y + 1.0) * cloud_shade(root.xz);
	tone = (0.90 + 0.20 * (INSTANCE_CUSTOM.g - 0.5)) * mix(vec3(1.05, 1.0, 0.86), vec3(0.96, 1.0, 1.0), INSTANCE_CUSTOM.b);
}

void fragment() {
	vec4 c = texture(picture, UV);
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
	ALBEDO = c.rgb * tone;
	ALPHA = cut(c.a, UV, vec2(2048.0, 1024.0));
	ALPHA_SCISSOR_THRESHOLD = 0.40;
	ROUGHNESS = 1.0;
}
