class_name Camel
extends Node3D
## One two-humped camel with what it carries. Picks the mesh by distance and
## the gait by speed. Models: assets/tuya, made by manba/tuya.

const BODY := preload("res://assets/tuya/tuya.glb")
const PACK := preload("res://assets/tuya/yuk.glb")
const COATS := {
	"oqbosh": preload("res://assets/tuya/tuya_oqbosh.png"),
	"oddiy": preload("res://assets/tuya/tuya_oddiy.png"),
	"toq": preload("res://assets/tuya/tuya_toq.png"),
}
const PACK_PICTURE := preload("res://assets/tuya/yuk.png")
const NEAR := 11.0 # metres to the camera: the fine mesh
const MIDDLE := 40.0
const WALK := 1.6 # speeds the clips were made for
const PACE := 5.0

static var _paints := {}
static var _packs := {} # "yuk" and "egar": one mesh each

var player: AnimationPlayer
var skeleton: Skeleton3D
var speed := 0.0
var resting := false
var _fine: MeshInstance3D
var _middle: MeshInstance3D
var _far: MeshInstance3D
var _load: MeshInstance3D
var _small: Array[MeshInstance3D] = [] # halter, bell, rope: only seen close by
var _clip := ""
var _wait := 0.0
var _owed := 0.0


func _init(coat: String, main := false) -> void:
	var body: Node3D = BODY.instantiate()
	body.rotation.y = PI # made facing +z, the world rides towards -z
	add_child(body)
	player = body.find_child("AnimationPlayer", true, false)
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	skeleton = body.find_child("Skeleton3D", true, false)
	_fine = skeleton.get_node("tuya_yaqin")
	_middle = skeleton.get_node("tuya_orta")
	_far = skeleton.get_node("tuya_uzoq")
	for mesh: MeshInstance3D in [_fine, _middle, _far]:
		mesh.material_override = paint(COATS[coat])
		mesh.cast_shadow = Quality.cast()
	var pack: Node3D = PACK.instantiate()
	for piece: MeshInstance3D in pack.get_children():
		var bone: String = str(piece.name).split("__")[1]
		if bone != "egar" and (main or bone != "arqon"):
			_small.append(_hang(piece.mesh, bone))
	_load = _hang(_merged(pack, true), "egar")
	pack.free()
	player.play("turish")
	player.seek(randf() * 5.0)
	_clip = "turish"


## Bales on the back, or only the saddle.
func carry(bales: bool) -> void:
	if not _packs.has(bales):
		var pack := PACK.instantiate()
		_merged(pack, bales)
		pack.free()
	_load.mesh = _packs[bales]


## `now` is the speed over the ground, `far` the distance to the camera.
func step(delta: float, now: float, far: float) -> void:
	speed = now
	far /= float(Quality.of("fine"))
	_fine.visible = far < NEAR
	_middle.visible = far >= NEAR and far < MIDDLE
	_far.visible = far >= MIDDLE
	for piece in _small:
		piece.visible = far < NEAR * 2.0
	_gait()
	# A camel far away moves its legs less often; nobody sees it
	_owed += delta
	_wait -= delta
	if _wait <= 0.0:
		player.advance(_owed)
		_owed = 0.0
		_wait = 0.0 if far < NEAR * 2.0 else (0.05 if far < MIDDLE else 0.12)


func _gait() -> void:
	if resting:
		if _clip != "chok" and _clip != "yotish":
			_play("chok", 1.0, 0.3)
			player.queue("yotish")
		return
	if _clip == "chok" or _clip == "yotish":
		_play("turush", 1.3, 0.2)
		player.queue("turish")
	elif _clip == "turush" and player.current_animation == "turush" and speed < 0.4:
		return
	elif speed < 0.15:
		_play("turish", 1.0, 0.35)
	elif speed < 2.4:
		_play("yurish", speed / WALK, 0.3)
	else:
		_play("yelish", speed / PACE, 0.35)


func _play(clip: String, rate: float, blend: float) -> void:
	if clip != _clip:
		_clip = clip
		player.clear_queue()
		player.play(clip, blend)
	player.speed_scale = rate


## The seat between the humps: people are put here.
func seat() -> BoneAttachment3D:
	return socket("orindiq")


func socket(bone: String) -> BoneAttachment3D:
	var at := BoneAttachment3D.new()
	at.bone_name = bone
	skeleton.add_child(at)
	return at


func _hang(mesh: Mesh, bone: String) -> MeshInstance3D:
	var piece := MeshInstance3D.new()
	piece.mesh = mesh
	piece.material_override = paint(PACK_PICTURE)
	piece.cast_shadow = Quality.cast() if bone == "egar" else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	socket(bone).add_child(piece)
	return piece


static func paint(picture: Texture2D) -> StandardMaterial3D:
	if not _paints.has(picture):
		var p := StandardMaterial3D.new()
		p.albedo_texture = picture
		p.roughness = 1.0
		p.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
		if Quality.level < 2:
			p.diffuse_mode = BaseMaterial3D.DIFFUSE_LAMBERT_WRAP # soft wool; too pale in Forward+
		_paints[picture] = p
	return _paints[picture]


## Six things on the saddle become one mesh, so a camel costs few draw calls.
static func _merged(pack: Node3D, bales: bool) -> Mesh:
	if not _packs.has(bales):
		var tool := SurfaceTool.new()
		for piece: MeshInstance3D in pack.get_children():
			if str(piece.name).ends_with("__egar") and (bales or not str(piece.name).begins_with("yuk")):
				tool.append_from(piece.mesh, 0, Transform3D.IDENTITY)
		_packs[bales] = tool.commit()
	return _packs[bales]
