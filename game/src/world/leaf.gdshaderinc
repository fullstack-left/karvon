// What all plants share: wind, cut-out pictures and light through the leaves.

#include "res://src/world/map.gdshaderinc"

varying float light_in;

// Gusts run over the land along WIND; `soft` is how much this point bends.
vec2 sway(vec2 p, float soft) {
	float gust = textureLod(grain, p / 70.0 - WIND * TIME * 0.09, 0.0).r;
	float shiver = sin(TIME * 2.6 + p.x * 1.7 + p.y * 2.3) * 0.5 + sin(TIME * 4.3 + p.y * 3.1) * 0.25;
	return WIND * soft * (gust * 0.55 + shiver * (0.12 + 0.25 * gust));
}

// Small pictures lose their thin twigs; more of the edge is kept far away.
float cut(float alpha, vec2 uv, vec2 size) {
	vec2 dx = dFdx(uv * size);
	vec2 dy = dFdy(uv * size);
	float lod = max(0.5 * log2(max(dot(dx, dx), dot(dy, dy)) + 1e-8), 0.0);
	return alpha * (1.0 + lod * 0.30);
}

// A plant between the eye and the caravan melts away.
bool melts(float far, vec2 pixel) {
	return smoothstep(2.0, 7.5, far) < 0.05 + 0.95 * fract(52.98 * fract(dot(pixel, vec2(0.0671, 0.00584))));
}

void light() {
	float to = dot(NORMAL, LIGHT);
	float lit = clamp(to * 0.75 + 0.25, 0.0, 1.0);
	float here = LIGHT_IS_DIRECTIONAL ? light_in : 1.0;
	DIFFUSE_LIGHT += lit * here * ATTENUATION * LIGHT_COLOR / PI;
	// The sun behind a thin leaf
	float through = pow(clamp(dot(-VIEW, LIGHT), 0.0, 1.0), 5.0);
	DIFFUSE_LIGHT += vec3(0.95, 1.0, 0.45) * through * 0.55 * here * ATTENUATION * LIGHT_COLOR / PI;
}
