shader_type spatial;
render_mode cull_disabled, unshaded, shadows_disabled;
// One bird of a flock. since < 0: it sits and pecks. After that it rises,
// a moment later than its neighbour, and follows its own bend in the air.

uniform float since = -1.0;
uniform vec3 dark : source_color = vec3(0.21, 0.18, 0.16);
uniform vec3 pale : source_color = vec3(0.55, 0.48, 0.40);
varying vec3 tone;
uniform vec3 away = vec3(1.0, 0.5, 0.0);

void vertex() {
	float own = INSTANCE_CUSTOM.x;
	float t = max(since - own * 0.9, 0.0);
	float up = smoothstep(0.0, 0.35, t);
	float rate = mix(17.0, 13.0, INSTANCE_CUSTOM.y);
	float flap = sin(TIME * rate + own * 40.0) * up;
	vec3 v = VERTEX;
	// folded on the ground, open in the air
	v.x *= mix(1.0 - 0.75 * UV.x, 1.0, up);
	v.z += (1.0 - up) * UV.x * 0.10;
	v.y += UV.x * UV.x * 0.26 * flap + (1.0 - up) * max(0.0, sin(TIME * 3.0 + own * 50.0) - 0.8) * -0.12 * step(v.z, -0.05);
	vec3 there = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	vec3 fly = normalize(away + vec3(INSTANCE_CUSTOM.y - 0.5, INSTANCE_CUSTOM.z * 0.35, INSTANCE_CUSTOM.z - 0.5) * 0.75);
	// in the air they look where they fly
	vec3 fore = normalize(vec3(fly.x, fly.y * 0.35, fly.z));
	vec3 side = normalize(cross(fore, vec3(0.0, 1.0, 0.0)));
	vec3 top = cross(side, fore);
	vec3 seated = (MODEL_MATRIX * vec4(v, 0.0)).xyz;
	vec3 flying = side * v.x + top * v.y - fore * v.z;
	float gone = t * t * 1.6 / (1.0 + t * 0.22) + t * 1.2;
	vec3 bend = side * sin(t * 0.8 + own * 6.0) * t * 0.35 + vec3(0.0, sin(t * 2.1 + own * 9.0) * 0.25 * up, 0.0);
	VERTEX = there + mix(seated, flying, up) + fly * gone + bend;
	MODELVIEW_MATRIX = VIEW_MATRIX;
	tone = mix(dark, pale, UV.y) * (0.85 + 0.3 * INSTANCE_CUSTOM.z);
}

void fragment() {
	ALBEDO = tone;
}
