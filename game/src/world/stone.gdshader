shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
// Stones of the desert: sand-coloured, darker below, dust lying on top.

#include "res://src/world/map.gdshaderinc"

uniform sampler2DArray skin : source_color, filter_linear_mipmap, repeat_enable; // yer_rang.webp

varying vec3 at;
varying vec3 up;
varying float own;
varying float light_in;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	up = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	own = fract(MODEL_MATRIX[3].x * 0.37 + MODEL_MATRIX[3].z * 0.61);
	light_in = sunlit(MODEL_MATRIX[3].xz, MODEL_MATRIX[3].y + 0.5) * cloud_shade(MODEL_MATRIX[3].xz);
}

void fragment() {
	vec2 uv = abs(up.x) > abs(up.z) ? at.zy : at.xy;
	vec3 dust = texture(skin, vec3(at.xz * 0.30, 1.0)).rgb;
	float veins = texture(grain, uv * vec2(0.35, 1.1) + own).r + 0.5 * texture(grain, uv * 2.7).r;
	vec3 rock = mix(vec3(0.25, 0.195, 0.155), vec3(0.42, 0.34, 0.265), smoothstep(0.35, 1.15, veins)) * mix(0.80, 1.25, own);
	ALBEDO = mix(rock, dust * 0.9, 0.55 * smoothstep(0.55, 0.95, up.y)) * (0.70 + 0.30 * smoothstep(-0.4, 0.5, up.y));
	ROUGHNESS = 1.0;
}

void light() {
	float lit = clamp(dot(NORMAL, LIGHT) * 0.78 + 0.22, 0.0, 1.0); // the bright ground lights the dark side as well
	DIFFUSE_LIGHT += lit * (LIGHT_IS_DIRECTIONAL ? light_in : 1.0) * ATTENUATION * LIGHT_COLOR / PI;
}
