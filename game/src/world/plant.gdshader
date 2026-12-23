shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled;
// Bushes and trees close to the eye: assets/tabiat/osimlik.glb (made by
// manba/tabiat/osimlik.py). COLOR: r shade inside the crown, g how far it
// sways, b its own tint.

#include "res://src/world/leaf.gdshaderinc"

uniform sampler2D picture : source_color, filter_linear_mipmap, repeat_disable; // barg.png

varying vec3 tone;

void vertex() {
	vec3 root = MODEL_MATRIX[3].xyz;
	vec3 at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec2 blow = sway(at.xz, COLOR.g * 0.42);
	VERTEX += (vec4(blow.x, 0.0, blow.y, 0.0) * MODEL_MATRIX).xyz / dot(MODEL_MATRIX[1].xyz, MODEL_MATRIX[1].xyz);
	light_in = sunlit(root.xz, root.y + 1.0) * cloud_shade(root.xz);
	tone = COLOR.r * (0.86 + 0.16 * COLOR.b + 0.20 * (INSTANCE_CUSTOM.g - 0.5)) * mix(vec3(1.05, 1.0, 0.86), vec3(0.96, 1.0, 1.0), INSTANCE_CUSTOM.b);
}

void fragment() {
	vec4 c = texture(picture, UV);
	if (melts(-VERTEX.z, FRAGCOORD.xy)) {
		discard;
	}
	if (!FRONT_FACING) {
		NORMAL = -NORMAL; // turned back by the engine: a crown is lit as one round thing
	}
	ALBEDO = c.rgb * tone;
	ALPHA = cut(c.a, UV, vec2(2048.0, 2560.0));
	ALPHA_SCISSOR_THRESHOLD = 0.42;
	ROUGHNESS = 1.0;
}
