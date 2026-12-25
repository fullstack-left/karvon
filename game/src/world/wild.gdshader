shader_type spatial;
render_mode diffuse_lambert_wrap, specular_disabled;
// A gazelle or a fox. The mesh knows its legs (UV: which one, how much), its
// neck (UV2.x) and tail (UV2.y); INSTANCE_CUSTOM says what it does:
//   x the step (0..1), y 0 stands, 1 walks, 2 runs in leaps, z head down, w tone

uniform vec2 hip_z = vec2(-0.235, 0.275); // fore, hind
uniform vec2 hip_y = vec2(0.50, 0.52);
uniform vec2 knee_y = vec2(0.315, 0.30);
uniform vec3 neck = vec3(-0.26, 0.62, 1.05); // z, y and how far it bows
uniform float leap = 0.16;

vec2 turn(vec2 p, vec2 at, float a) { // in the plane (z, y)
	p -= at;
	return at + vec2(p.x * cos(a) - p.y * sin(a), p.x * sin(a) + p.y * cos(a));
}

void vertex() {
	float gait = INSTANCE_CUSTOM.y;
	float walk = clamp(gait, 0.0, 1.0);
	float run = clamp(gait - 1.0, 0.0, 1.0);
	int leg = int(UV.x + 0.5);
	vec2 p = VERTEX.zy;
	vec2 n = NORMAL.zy;
	if (leg > 0) {
		int pair = (leg - 1) / 2;
		float mate = float((leg - 1) % 2);
		// walk: diagonal, one after another; run: both fore, then both hind
		float at = INSTANCE_CUSTOM.x + mix(float(pair) * 0.25 + mate * 0.5, float(pair) * 0.45 + mate * 0.07, run);
		float swing = sin(at * TAU) * mix(0.36 * walk, 0.88, run);
		float lift = max(0.0, cos(at * TAU)) * mix(0.55 * walk, 1.25, run);
		float low = UV.y * smoothstep(0.02, -0.03, p.y - knee_y[pair]);
		float bend = lift * low * (pair == 0 ? 1.0 : 0.8);
		p = turn(p, vec2(hip_z[pair], knee_y[pair]), bend);
		p = turn(p, vec2(hip_z[pair], hip_y[pair]), -swing * UV.y);
		n = turn(n, vec2(0.0), bend - swing * UV.y);
	}
	float bow = (INSTANCE_CUSTOM.z * neck.z + run * 0.22 + sin(INSTANCE_CUSTOM.x * TAU * 2.0) * 0.05 * walk) * UV2.x;
	p = turn(p, neck.xy, bow);
	n = turn(n, vec2(0.0), bow);
	p.y += UV2.y * UV2.y * (0.10 * run + 0.02 * sin(TIME * 5.0 + INSTANCE_CUSTOM.w * 40.0));
	// the whole body rocks and flies
	float rock = sin((INSTANCE_CUSTOM.x + 0.12) * TAU) * 0.15 * run;
	p = turn(p, vec2(0.0, hip_y.x), rock);
	n = turn(n, vec2(0.0), rock);
	p.y += (max(0.0, sin((INSTANCE_CUSTOM.x + 0.55) * TAU)) * leap) * run;
	VERTEX.zy = p;
	NORMAL.zy = n;
}

void fragment() {
	vec3 c = COLOR.rgb;
	ALBEDO = mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(vec3(0.04045), c));
	ROUGHNESS = 1.0;
}
