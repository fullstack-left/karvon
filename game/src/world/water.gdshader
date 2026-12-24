shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
// Slow muddy river. It mirrors the sky of this very hour at a low angle, gives
// back sparks of the sun or the moon, clears towards the bank and licks it with
// thin foam. Opaque: see-through water costs phones too much, so the bed is only
// told from the baked heights.

#include "map.gdshaderinc"

uniform vec3 deep : source_color = vec3(0.23, 0.29, 0.24);
uniform vec3 light : source_color = vec3(0.40, 0.42, 0.32);
uniform vec3 bank : source_color = vec3(0.60, 0.52, 0.37);
uniform vec3 above : source_color = vec3(0.33, 0.54, 0.74); // sky overhead
uniform vec3 edge : source_color = vec3(0.89, 0.78, 0.61); // sky at the horizon
uniform vec3 glow : source_color = vec3(1.0, 0.9, 0.74);
uniform float spark = 1.0;
uniform vec3 lamp = vec3(0.0, 1.0, 0.0); // the sun, by night the moon

varying vec2 place;

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

void fragment() {
	float a = texture(grain, place / 23.0 + vec2(TIME * 0.010, TIME * 0.006)).r - 0.5;
	float b = texture(grain, place / 7.0 - vec2(TIME * 0.018, TIME * 0.005)).r - 0.5;
	float water = -1.0 - texture(heights, map_uv(place)).r; // metres down to the bed
	float far = -VERTEX.z;
	float calm = smoothstep(150.0, 10.0, far); // small waves melt together far away

	vec3 n = normalize(vec3((a * 0.5 + b) * (0.10 + 0.34 * calm), 1.0, (a - b * 0.7) * (0.10 + 0.34 * calm)));
	vec3 eye = normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz);
	float up = clamp(dot(eye, n), 0.0, 1.0);
	float mirror = 0.04 + 0.80 * pow(1.0 - up, 4.0);
	vec3 sky = mix(edge, above, smoothstep(0.02, 0.45, reflect(-eye, n).y));

	vec3 color = mix(deep, light, smoothstep(-0.25, 0.30, a + b * 0.6));
	color = mix(color, bank, 0.75 * smoothstep(0.75, 0.0, water + b * 0.3));
	// Two thin lines that come to the bank and die there
	float lick = fract(water * 1.6 + a * 1.3 + TIME * 0.11);
	float foam = smoothstep(0.80, 0.97, lick) * smoothstep(1.0, 0.985, lick) * smoothstep(0.62, 0.10, water) + smoothstep(0.07, 0.0, water + b * 0.12);
	foam = clamp(foam * (0.55 + b * 1.6), 0.0, 1.0) * smoothstep(120.0, 40.0, far);
	color = mix(color, vec3(0.86, 0.84, 0.76), foam * 0.75);

	float hit = max(dot(n, normalize(eye + lamp)), 0.0);
	ALBEDO = color * (1.0 - mirror);
	EMISSION = sky * mirror + glow * spark * pow(hit, 260.0) * (0.4 + calm);
}
