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

var player := AnimationPlayer.new()
var skeleton: Skeleton3D
var who := "" # set for those who also take part in scenes
var away := false # is somewhere else now: not drawn
var _fine: Array[MeshInstance3D] = []
var _far: MeshInstance3D
var _clip := ""
var _owed := 0.0
var _wait := 0.0


func _init(model: String, clip := "turish") -> void:
	var body: Node3D = (load(FOLDER % (model + ".glb")) as PackedScene).instantiate()
	body.rotation.y = PI # made facing +z, the world looks towards -z
	add_child(body)
	skeleton = body.find_child("Skeleton3D", true, false)
	var skin := Camel.paint(load(FOLDER % (model + ".png")))
	for piece: Node in skeleton.get_children():
		if piece is MeshInstance3D:
			_fine.append(piece)
	_far = _far_piece(model)
	skeleton.add_child(_far)
	for mesh: MeshInstance3D in _fine + [_far]:
		mesh.material_override = skin
		mesh.cast_shadow = Quality.cast() if mesh != _far else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	body.add_child(player)
	player.root_node = NodePath("..")
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	player.add_animation_library("", _moves())
	play(clip, 0.0)
	player.seek(randf() * player.current_animation_length)
	step(0.0, 0.0)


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
	_owed += delta
	_wait -= delta
	if visible and _wait <= 0.0:
		player.advance(_owed)
		_owed = 0.0
		_wait = 0.0 if far < NEAR * 1.5 else 0.06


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
