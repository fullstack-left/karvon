class_name Camel
extends Node3D
## One animal of the caravan with what it carries: the camels first of all,
## but horses, donkeys and carts walk by the same rules. Picks the mesh by
## distance and the gait by speed. The coat says what animal it is.
## Models: assets/tuya, assets/hayvon, made by manba/tuya, manba/ot, manba/eshak.

const NEAR := 11.0 # metres to the camera: the fine mesh
const MIDDLE := 40.0
## walk, pace: speeds the clips were made for; pack: pieces on the back when
## empty and when loaded; run: a clip for more than a trot
const KINDS := {
	"tuya": {"folder": "res://assets/tuya/", "pack": "yuk", "walk": 1.6, "pace": 5.0, "trot": 2.4, "lies": true},
	"ot": {"folder": "res://assets/hayvon/", "pack": "ot_anjom", "walk": 1.7, "pace": 3.8, "trot": 2.5, "run": 7.0, "gallop": 10.0},
	"eshak": {"folder": "res://assets/hayvon/", "pack": "eshak_anjom", "walk": 1.4, "pace": 3.2, "trot": 2.1},
}
const CART := "res://assets/hayvon/arava.glb"
const WHEEL := 0.95 # metres, half of its height

static var _paints := {}
static var _packs := {} # "ot_anjom true": merged mesh
static var _scenes := {} # kept, so that nothing is read twice

var coat := ""
var kind := ""
var player: AnimationPlayer
var skeleton: Skeleton3D
var speed := 0.0
var resting := false
var cart: Node3D # behind a horse in harness
var driver: Person # on the cart
var _body: Node3D
var _fine: MeshInstance3D
var _middle: MeshInstance3D
var _far: MeshInstance3D
var _load: MeshInstance3D
var _small: Array[MeshInstance3D] = [] # halter, bell, rope: only seen close by
var _wheels: Array[Node3D] = []
var _cart_near: Array[Node3D] = []
var _cart_far: Array[Node3D] = []
var _clip := ""
var _wait := 0.0
var _seen := true # stood before the camera a frame ago
var _owed := 0.0


## `main`: Oqbosh, with every tassel. `wheels`: harnessed to a cart.
func _init(what: String, main := false, wheels := false) -> void:
	coat = what
	kind = what.get_slice("_", 0) if what.get_slice("_", 0) in KINDS else "tuya"
	var spec: Dictionary = KINDS[kind]
	_body = scene(spec.folder + kind + ".glb").instantiate()
	_body.rotation.y = PI # made facing +z, the world rides towards -z
	add_child(_body)
	player = _body.find_child("AnimationPlayer", true, false)
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	skeleton = _body.find_child("Skeleton3D", true, false)
	_fine = skeleton.get_node(kind + "_yaqin")
	_middle = skeleton.get_node(kind + "_orta")
	_far = skeleton.get_node(kind + "_uzoq")
	var skin: Texture2D = load(spec.folder + ("tuya_" + what if kind == "tuya" else what) + ".png")
	for mesh: MeshInstance3D in [_fine, _middle, _far]:
		mesh.material_override = paint(skin)
		mesh.cast_shadow = Quality.cast()
	var pack: Node3D = scene(spec.folder + spec.pack + ".glb").instantiate()
	for piece: MeshInstance3D in pack.find_children("*", "MeshInstance3D", true, false):
		var bone: String = str(piece.name).split("__")[1]
		if bone != "egar" and (main or bone != "arqon") and not (kind == "eshak" and bone == "jilov"):
			_small.append(_hang(piece.mesh, bone))
	pack.free()
	_load = _hang(_pack_mesh(false), "egar")
	if wheels:
		_harness()
	player.play("turish")
	player.seek(randf() * 5.0)
	_clip = "turish"


## Bales on the back (or in the cart), or only the saddle.
func carry(bales: bool) -> void:
	if cart:
		for piece in _cart_near + _cart_far:
			if str(piece.name).begins_with("yuk"):
				piece.set_meta("empty", not bales)
	else:
		_load.mesh = _pack_mesh(bales)


## Without saddle and halter: nobody's animal.
func strip() -> void:
	_load.visible = false
	for piece in _small:
		piece.queue_free()
	_small.clear()


## `now` is the speed over the ground, `far` the distance to the camera.
func step(delta: float, now: float, far: float) -> void:
	speed = now
	far /= float(Quality.of("fine"))
	_fine.visible = far < NEAR
	_middle.visible = far >= NEAR and far < MIDDLE
	_far.visible = far >= MIDDLE
	for piece in _small:
		piece.visible = far < NEAR * 2.0
	if cart:
		for piece in _cart_near:
			piece.visible = far < NEAR * 2.4 and not piece.get_meta("empty", false)
		for piece in _cart_far:
			piece.visible = far >= NEAR * 2.4 and not piece.get_meta("empty", false)
		for wheel in _wheels:
			wheel.rotate_x(now * delta / WHEEL)
		driver.step(delta, far * float(Quality.of("fine")))
	_gait()
	# Far away, and even more behind the camera, it moves its legs less often
	_owed += delta
	_wait -= delta
	var seen := not is_inside_tree() or CameraRig.sees(global_position, 6.0 if cart else 3.0)
	if _wait <= 0.0 or seen and not _seen:
		player.advance(_owed)
		_owed = 0.0
		_wait = Quality.of("unseen") if not seen else (0.0 if far < NEAR * 2.0 else (0.05 if far < MIDDLE else 0.12))
	_seen = seen


func _gait() -> void:
	var spec: Dictionary = KINDS[kind]
	if resting and spec.get("lies", false):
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
	elif speed < spec.trot:
		_play("yurish", speed / spec.walk, 0.3)
	elif speed < spec.get("run", INF):
		_play("yelish", speed / spec.pace, 0.35)
	else:
		_play("chopish", speed / spec.gallop, 0.25)


func _play(clip: String, rate: float, blend: float) -> void:
	if clip != _clip:
		_clip = clip
		player.clear_queue()
		player.play(clip, blend)
	player.speed_scale = rate


## The seat: people are put here.
func seat() -> Node3D:
	return socket("orindiq")


func socket(bone: String) -> BoneAttachment3D:
	var at := BoneAttachment3D.new()
	at.bone_name = bone
	skeleton.add_child(at)
	return at


func _hang(mesh: Mesh, bone: String) -> MeshInstance3D:
	var piece := MeshInstance3D.new()
	piece.mesh = mesh
	piece.material_override = paint(load(KINDS[kind].folder + KINDS[kind].pack + ".png"))
	piece.cast_shadow = Quality.cast() if bone == "egar" else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	socket(bone).add_child(piece)
	return piece


## The cart is as stiff as its shafts: it turns with the horse.
func _harness() -> void:
	cart = scene(CART).instantiate()
	_body.add_child(cart)
	var wood := paint(load("res://assets/hayvon/arava.png"))
	for piece: MeshInstance3D in cart.find_children("*", "MeshInstance3D", true, false):
		var name := str(piece.name)
		piece.material_override = wood
		piece.cast_shadow = Quality.cast()
		if name.ends_with("_uzoq"):
			_cart_far.append(piece)
		elif name.begins_with("xomut"):
			_load.mesh = piece.mesh
			_load.material_override = wood
			piece.visible = false
		else:
			_cart_near.append(piece)
			if name.begins_with("gildirak"):
				_wheels.append(piece)
			elif name in ["yuk_2", "yuk_3"]: # one kind of load is enough
				piece.set_meta("empty", true)
				piece.visible = false
				_cart_near.erase(piece)
	driver = Person.new("dehqon", "otirish")
	driver.rotation.y = PI
	cart.find_child("orindiq", true, false).add_child(driver)


static func scene(path: String) -> PackedScene:
	if not _scenes.has(path):
		_scenes[path] = load(path)
	return _scenes[path]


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


## The things on the saddle become one mesh, so an animal costs few draw calls.
func _pack_mesh(bales: bool) -> Mesh:
	var spec: Dictionary = KINDS[kind]
	var key: String = "%s %s" % [spec.pack, bales]
	if not _packs.has(key):
		var pack: Node3D = scene(spec.folder + spec.pack + ".glb").instantiate()
		var tool := SurfaceTool.new()
		for piece: MeshInstance3D in pack.find_children("*__egar", "MeshInstance3D", true, false):
			var name := str(piece.name)
			if name.begins_with("yuk") and not bales or name.begins_with("egar_bosh") or (kind == "eshak" and name.begins_with("yuk_2")):
				continue
			tool.append_from(piece.mesh, 0, Transform3D.IDENTITY)
		_packs[key] = tool.commit()
		pack.free()
	return _packs[key]
