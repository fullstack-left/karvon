class_name Heaven
extends Node3D
## Sky, light and dust. Colours follow the height of the sun; the dust hides
## the end of the world, so fog and horizon are always the same colour.

const FAR := 380.0 # the dome, behind the last tile; times Quality "sight"
const CLEAR := [40.0, 330.0] # where the dust begins and where nothing is seen
const STORM := [4.0, 46.0]

## height of the sun (sine), sky above, horizon and dust, light, its power, shade, its power
const TIMES := [
	[-0.30, Color(0.035, 0.060, 0.140), Color(0.110, 0.140, 0.230), Color(0.55, 0.66, 0.95), 0.0, Color(0.36, 0.44, 0.74), 0.36],
	[-0.12, Color(0.060, 0.090, 0.200), Color(0.270, 0.200, 0.240), Color(0.80, 0.50, 0.45), 0.0, Color(0.42, 0.42, 0.66), 0.32],
	[0.00, Color(0.220, 0.300, 0.480), Color(0.860, 0.500, 0.310), Color(1.00, 0.52, 0.28), 0.25, Color(0.56, 0.52, 0.66), 0.38],
	[0.16, Color(0.310, 0.470, 0.660), Color(0.900, 0.700, 0.490), Color(1.00, 0.76, 0.50), 1.05, Color(0.68, 0.68, 0.84), 0.40],
	[0.45, Color(0.330, 0.540, 0.740), Color(0.890, 0.780, 0.610), Color(1.00, 0.90, 0.74), 1.25, Color(0.74, 0.76, 0.90), 0.40],
	[1.00, Color(0.290, 0.520, 0.760), Color(0.870, 0.800, 0.680), Color(1.00, 0.95, 0.86), 1.15, Color(0.76, 0.80, 0.92), 0.44],
]
## The same light looks different with a shadow map (Compatibility) and in
## Forward+, where colours are mixed as in nature: [light, shade] for each level.
const BALANCE := [[1.0, 1.0], [0.40, 1.0], [1.25, 0.55]]
const STORM_DUST := Color(0.66, 0.47, 0.29)

var clock: Clock
var storm := 0.0 # 0..1, see Storm
var env := Environment.new()
var light := DirectionalLight3D.new()
var dome := MeshInstance3D.new()
var stars := MeshInstance3D.new()
var moon := MeshInstance3D.new()
var figure := MeshInstance3D.new() # the star camel of the emblem, only in the menu
var named := {} # the seven and the one that stays: name -> direction
var mirror: ShaderMaterial # the water that gives this sky back
var _drawn: Array = [] # what the sky was last painted for
var _dome_paint := ShaderMaterial.new()
var _star_paint := ShaderMaterial.new()
var _moon_paint := ShaderMaterial.new()
var _figure_paint := ShaderMaterial.new()


func _init(time: Clock) -> void:
	clock = time
	env.background_mode = Environment.BG_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_depth_curve = 1.7 # clear up to the walls of a town, then quickly closed
	env.fog_sky_affect = 0.0
	var world := WorldEnvironment.new()
	world.environment = env
	add_child(world)
	add_child(light)
	_spend()

	var ball := SphereMesh.new()
	ball.radius = far()
	ball.height = far() * 2.0
	ball.radial_segments = 32
	ball.rings = 24
	ball.flip_faces = true
	_dome_paint.shader = preload("res://src/world/dome.gdshader")
	_dome_paint.render_priority = 2 # after everything that hides it, see Terrain
	ball.material = _dome_paint
	dome.mesh = ball
	_star_paint.shader = preload("res://src/world/stars.gdshader")
	var sky: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/stars.json"))
	named = sky.named
	stars.mesh = _star_mesh(sky.stars + sky.dust, _star_paint)
	_figure_paint.shader = _star_paint.shader
	figure.mesh = _star_mesh(sky.camel.map(func(p: Array) -> Array: return p + [3.1, 9000]), _figure_paint)
	figure.visible = false
	var disc := QuadMesh.new()
	disc.size = Vector2.ONE * far() * 0.053
	_moon_paint.shader = preload("res://src/world/moon.gdshader")
	disc.material = _moon_paint
	moon.mesh = disc
	for node: MeshInstance3D in [dome, stars, moon, figure]:
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.extra_cull_margin = 400.0
		add_child(node)


static func far() -> float:
	return FAR * float(Quality.of("sight"))


## As much light and shade as this device can draw.
func _spend() -> void:
	if Quality.of("glow"): # Forward+ only, see Quality
		env.adjustment_enabled = true
		env.adjustment_contrast = 1.14
		env.adjustment_saturation = 1.18
		env.glow_enabled = true
		env.glow_intensity = 0.35
		env.glow_bloom = 0.0
		env.glow_hdr_threshold = 1.0
		env.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	var size: int = Quality.of("shadow_size")
	if size > 0:
		RenderingServer.directional_shadow_atlas_set_size(size, true)
		light.shadow_enabled = true
		light.directional_shadow_max_distance = Quality.of("shadow_far")
		light.directional_shadow_mode = [DirectionalLight3D.SHADOW_ORTHOGONAL, DirectionalLight3D.SHADOW_ORTHOGONAL,
				DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS, 0, DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS][Quality.of("shadow_parts")]
		light.directional_shadow_blend_splits = Quality.level > 1
		light.shadow_blur = 1.4
		light.shadow_normal_bias = 2.2
		light.shadow_bias = 0.06
		light.light_angular_distance = 0.3 if Quality.level > 1 else 0.0 # soft far from its owner
		RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_HIGH if Quality.level > 1 else RenderingServer.SHADOW_QUALITY_SOFT_LOW)
	if Quality.of("air"):
		env.ssao_enabled = true
		env.ssao_radius = 1.4
		env.ssao_intensity = 2.2
		env.volumetric_fog_enabled = true
		env.volumetric_fog_density = 0.0007
		env.volumetric_fog_length = 180.0
		env.volumetric_fog_anisotropy = 0.65
		env.volumetric_fog_ambient_inject = 0.0
		env.volumetric_fog_sky_affect = 0.0


## Call after the camera has moved.
func update(eye: Vector3) -> void:
	# In a town and in most scenes time stands still and so does the camera
	var now_is := [clock.day, clock.time, storm, eye, light.shadow_enabled]
	if now_is == _drawn:
		return
	_drawn = now_is
	var sun := clock.sun()
	var now := colors(sun.y)
	var dust: Color = now[1].lerp(STORM_DUST * clampf(now[1].get_luminance() * 1.5, 0.10, 1.0), storm)
	var night := clock.night()
	dome.position = eye
	stars.transform = Transform3D(clock.stars().scaled(Vector3.ONE * far() * 0.9), eye)
	stars.visible = night > 0.01 and storm < 0.95
	_star_paint.set_shader_parameter("power", night * (1.0 - storm))
	figure.transform = stars.transform

	env.background_color = dust
	env.fog_light_color = dust
	env.fog_depth_begin = lerpf(CLEAR[0], STORM[0], storm)
	env.fog_depth_end = lerpf(CLEAR[1] * float(Quality.of("sight")), STORM[1], pow(storm, 0.35))
	if env.volumetric_fog_enabled:
		env.volumetric_fog_albedo = dust
		env.volumetric_fog_density = 0.0007 + 0.05 * storm * storm
	env.ambient_light_color = now[4].lerp(STORM_DUST, storm * 0.5)
	var balance: Array = BALANCE[Quality.level if light.shadow_enabled else 0]
	env.ambient_light_energy = now[5] * balance[1]
	_dome_paint.set_shader_parameter("top", now[0].lerp(dust, storm))
	_dome_paint.set_shader_parameter("dust", dust)
	_dome_paint.set_shader_parameter("sun", sun)
	_dome_paint.set_shader_parameter("glow", now[2] * (1.0 - storm) * (1.0 - night))

	var face := clock.moon()
	moon.position = eye + face * far() * 0.85
	moon.visible = face.y > -0.08 and storm < 0.9
	moon.look_at_from_position(moon.position, eye, Vector3.UP if absf(face.y) < 0.98 else Vector3.RIGHT, true)
	_moon_paint.set_shader_parameter("age", clock.moon_age())
	_moon_paint.set_shader_parameter("power", lerpf(0.25, 1.0, night) * (1.0 - storm))

	# One lamp for both: it changes hands while the sun gives no light
	var from := sun
	light.light_color = now[2]
	light.light_energy = now[3] * (1.0 - 0.75 * storm)
	if sun.y < -0.05:
		var high := smoothstep(0.02, 0.35, face.y) * clock.moon_light()
		from = Vector3(0.25, 0.9, 0.35).lerp(face, high).normalized()
		light.light_color = Color(0.58, 0.70, 1.0)
		light.light_energy = (0.16 + 0.42 * high) * smoothstep(0.05, 0.25, -sun.y) * (1.0 - 0.6 * storm)
	if mirror:
		mirror.set_shader_parameter("above", now[0].lerp(dust, storm))
		mirror.set_shader_parameter("edge", dust)
		mirror.set_shader_parameter("glow", light.light_color)
		mirror.set_shader_parameter("spark", light.light_energy)
		mirror.set_shader_parameter("lamp", from)
	light.light_energy *= balance[0]
	light.look_at_from_position(Vector3.ZERO, -from, Vector3.UP if absf(from.y) < 0.99 else Vector3.RIGHT)


## [sky, dust, light, power, shade, shade power] for this height of the sun.
static func colors(high: float) -> Array:
	var i := 1
	while i < TIMES.size() - 1 and high > TIMES[i][0]:
		i += 1
	var a: Array = TIMES[i - 1]
	var b: Array = TIMES[i]
	var t := clampf((high - a[0]) / (b[0] - a[0]), 0.0, 1.0)
	return range(1, 7).map(func(k: int) -> Variant: return lerp(a[k], b[k], t))


func show_figure(power: float) -> void:
	figure.visible = power > 0.01
	_figure_paint.set_shader_parameter("power", power)


## Every star is a small square that the shader turns to the eye.
func _star_mesh(list: Array, paint_with: Material) -> ArrayMesh:
	var points := PackedVector3Array()
	var corners := PackedVector2Array()
	var paint := PackedColorArray()
	for star: Array in list:
		var dir := Vector3(star[0], star[1], star[2])
		var tone := Color(1.0, 0.80, 0.62).lerp(Color(0.72, 0.84, 1.0), clampf((star[4] - 3500.0) / 6500.0, 0.0, 1.0))
		tone.a = clampf(pow(2.0, -star[3] * 0.50), 0.03, 1.0) # softer than the real scale
		for corner: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, -1), Vector2(1, 1), Vector2(-1, 1)]:
			points.append(dir)
			corners.append(corner)
			paint.append(tone)
	var parts := []
	parts.resize(Mesh.ARRAY_MAX)
	parts[Mesh.ARRAY_VERTEX] = points
	parts[Mesh.ARRAY_TEX_UV] = corners
	parts[Mesh.ARRAY_COLOR] = paint
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, parts)
	mesh.surface_set_material(0, paint_with)
	return mesh
