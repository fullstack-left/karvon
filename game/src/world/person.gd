class_name Person
extends Node3D
## One man or woman: standing, walking, riding, at the fire, in a fight.
## Models: assets/odam, made by manba/odam. All share one skeleton and one set
## of movements, so a new face costs only a mesh and a picture.

const FOLDER := "res://assets/odam/%s"
const MOVES := preload("res://assets/odam/harakatlar.glb")
const NEAR := 11.0 # metres to the camera: the fine mesh
const LOST := 90.0 # farther than this nobody is drawn
const WALK := 1.35 # speeds the clips were made for
const RUN := 3.6

static var _library: AnimationLibrary
static var _far_meshes := {}
static var _skins := {}
static var _bodies := {} # kept, so that nobody is read from the disk twice

var player := AnimationPlayer.new()
var skeleton: Skeleton3D
var model := "" # his files in assets/odam
var who := "" # set for those who also take part in scenes
var away := false # is somewhere else now: not drawn
var _fine: Array[MeshInstance3D] = []
var _far: MeshInstance3D
var talking := false # moves the lips
var mood := 1 # 0 cross, 1 calm, 2 pleased: read on the face
var _face: MeshInstance3D
var _blink := randf_range(0.5, 4.0) # seconds until the eyes close
var _time := randf() * 9.0
var _clip := ""
var _owed := 0.0
var _wait := 0.0
var _seen := true # stood before the camera a frame ago


func _init(face: String, clip := "turish") -> void:
	model = face
	var file := best(model)
	var body: Node3D = _body(file).instantiate()
	body.rotation.y = PI # made facing +z, the world looks towards -z
	add_child(body)
	skeleton = body.find_child("Skeleton3D", true, false)
	for piece: Node in skeleton.get_children():
		if piece is MeshInstance3D:
			_fine.append(piece)
			piece.material_override = _skin(file)
			if piece.get_blend_shape_count() > 0:
				_face = piece
	_far = _far_piece(model)
	_far.material_override = _skin(model)
	skeleton.add_child(_far)
	for mesh: MeshInstance3D in _fine + [_far]:
		mesh.cast_shadow = Quality.cast() if mesh != _far else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	body.add_child(player)
	player.root_node = NodePath("..")
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	player.add_animation_library("", _moves())
	play(clip, 0.0)
	player.seek(randf() * player.current_animation_length)
	step(0.0, 0.0)


static func best(model: String) -> String:
	return model + "_hd" if Quality.of("rich") and ResourceLoader.exists(FOLDER % (model + "_hd.glb")) else model


static func _body(file: String) -> PackedScene:
	if not _bodies.has(file):
		_bodies[file] = load(FOLDER % (file + ".glb"))
	return _bodies[file]


## Everything one face needs, read ahead of time.
static func warm(model: String) -> void:
	_body(best(model))
	_skin(best(model))
	_far_piece(model).free()


## Starts a movement; `after` follows when it is over.
func play(clip: String, blend := 0.25, rate := 1.0, after := "") -> void:
	player.speed_scale = rate
	if clip == _clip:
		return
	_clip = clip
	player.clear_queue()
	player.play(clip, blend)
	if after != "":
		player.queue(after)


## Stands, walks or runs, as fast as he moves over the ground.
func go(speed: float) -> void:
	if speed < 0.15:
		play("turish")
	elif speed < 2.3:
		play("yurish", 0.25, speed / WALK)
	else:
		play("yugurish", 0.25, speed / RUN)


## Into the saddle of a camel.
func mount(camel: Camel) -> void:
	camel.seat().add_child(self)
	rotation.y = PI # the seat looks the way the model was made
	play("minish_turish", 0.0)


func ride(speed: float) -> void:
	if speed < 0.15:
		play("minish_turish", 0.4)
	else:
		play("minish_yurish", 0.4, clampf(speed / 2.6, 0.7, 1.9))


func step(delta: float, far: float) -> void:
	far /= float(Quality.of("fine"))
	visible = far < LOST and not away
	for mesh in _fine:
		mesh.visible = far < NEAR
	_far.visible = far >= NEAR
	if _face and _face.visible and visible:
		_live(delta)
	_owed += delta
	_wait -= delta
	if not visible:
		return
	var seen := not is_inside_tree() or CameraRig.sees(global_position)
	if _wait <= 0.0 or seen and not _seen:
		player.advance(_owed)
		_owed = 0.0
		_wait = Quality.of("unseen") if not seen else (0.0 if far < NEAR * 1.5 else 0.06)
	_seen = seen


## Eyes that close and lips that move, only on faces one can see.
func _live(delta: float) -> void:
	_time += delta
	_blink -= delta
	if _blink < -0.16:
		_blink = randf_range(1.6, 5.5)
	_shape("kiprik", 1.0 - absf(_blink + 0.08) / 0.08 if _blink < 0.0 else 0.0)
	var word := maxf(0.0, sin(_time * 13.0) * 0.6 + sin(_time * 7.3) * 0.5) if talking else 0.0
	_shape("ogiz", word * 0.75)
	_shape("qovoq", 1.0 if mood == 0 else (0.5 + 0.5 * sin(_time * 0.9) if talking and mood == 1 else 0.0))
	_shape("jilmay", 0.85 + 0.15 * sin(_time * 1.3) if mood == 2 else 0.0)


func _shape(name: String, much: float) -> void:
	var i := _face.find_blend_shape_by_name(name)
	if i >= 0:
		_face.set_blend_shape_value(i, clampf(much, 0.0, 1.0))


## Colour, and on better devices the weave of the cloth and the wrinkles.
static func _skin(file: String) -> StandardMaterial3D:
	if not _skins.has(file):
		var end := ".webp" if file.ends_with("_hd") else ".png"
		var p: StandardMaterial3D = Camel.paint(load(FOLDER % (file + end)))
		if Quality.of("detail") > 0.0 and ResourceLoader.exists(FOLDER % (file + "_n" + end)):
			p.normal_enabled = true
			p.normal_texture = load(FOLDER % (file + "_n" + end))
		if ResourceLoader.exists(FOLDER % (file + "_orm" + end)):
			var three: Texture2D = load(FOLDER % (file + "_orm" + end))
			p.ao_enabled = true
			p.ao_texture = three
			p.roughness_texture = three
			p.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
			p.specular_mode = BaseMaterial3D.SPECULAR_SCHLICK_GGX
		_skins[file] = p
	return _skins[file]


static func _moves() -> AnimationLibrary:
	if _library == null:
		var scene := MOVES.instantiate()
		var from: AnimationPlayer = scene.find_child("AnimationPlayer", true, false)
		_library = from.get_animation_library("")
		scene.free()
	return _library


static func _far_piece(who: String) -> MeshInstance3D:
	if not _far_meshes.has(who):
		var scene := (load(FOLDER % (who + "_uzoq.glb")) as PackedScene).instantiate()
		var piece: MeshInstance3D = scene.find_children("*", "MeshInstance3D", true, false)[0]
		_far_meshes[who] = [piece.mesh, piece.skin]
		scene.free()
	var out := MeshInstance3D.new()
	out.mesh = _far_meshes[who][0]
	out.skin = _far_meshes[who][1]
	out.skeleton = NodePath("..")
	return out
