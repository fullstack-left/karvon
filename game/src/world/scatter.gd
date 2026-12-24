class_name Scatter
extends Node3D
## Bushes and trees around the caravan. Flora says what grows in every square
## of two endless grids. Far ones are single pictures in one draw call; those
## close by get their real mesh, one draw call for every kind in sight.
## Nothing is created on the way: a square left behind gives its place away.

## [metres between two bushes at most, how far bushes are seen, how far their
## meshes, trees' meshes, and where the meshes with all their twigs end]
const SPEND := [[8.5, 230.0, 30.0, 42.0, 0.0], [6.5, 290.0, 46.0, 70.0, 0.0], [5.0, 330.0, 90.0, 130.0, 48.0]]
const TREE_GAP := 7.5
const MOVE := 4.0 # metres between two choices of what is close
const AT_ONCE := 50.0 # metres that are planted at once after a jump, the rest in the next frames


static var budget := 700 # microseconds in one frame for the squares that come into sight


## One endless grid of squares, `n` in every direction.
class Grid:
	var trees: bool
	var gap: float
	var n: int
	var base := Vector2i(1 << 20, 0)
	var cells: Array[Vector2i] = [] # which square is held now
	var slots := PackedInt32Array() # its picture, or -1
	var goal := Vector2i(1 << 20, 0) # the base it is being moved to
	var rows := 0 # so many rows of that are done


var flora: Flora
var grids: Array[Grid] = []
var cards := MultiMeshInstance3D.new()
var used := 0
var _spend: Array
var _homes := PackedInt32Array() # picture -> grid and square that own it
var _kind := PackedByteArray()
var _spot: Array[Transform3D] = []
var _dice := PackedColorArray()
var _near: Array[MultiMeshInstance3D] = [] # meshes: light ones, then those with all twigs
var _set := Vector2(1e9, 0) # where the meshes were last chosen from
var _card_paint: ShaderMaterial
var _shade: Shadows # soft patches, where there is no shadow map
var _sun := Vector3.UP


func _init(land: Ground, card_paint: ShaderMaterial, plant_paint: ShaderMaterial) -> void:
	_spend = SPEND[Quality.level]
	flora = Flora.new(land)
	_card_paint = card_paint
	card_paint.set_shader_parameter("picture", load("res://assets/tabiat/karta.png"))
	card_paint.set_shader_parameter("near_bush", _spend[2])
	card_paint.set_shader_parameter("near_tree", _spend[3])
	plant_paint.set_shader_parameter("picture", load("res://assets/tabiat/barg.png"))
	var most := 0
	for trees: bool in [false, true]:
		var g := Grid.new()
		g.trees = trees
		g.gap = TREE_GAP if trees else _spend[0]
		g.n = int(ceil((Terrain.sight() - 20.0 if trees else _spend[1]) * 2.0 / g.gap))
		g.cells.resize(g.n * g.n)
		g.cells.fill(Vector2i(1 << 20, 0))
		g.slots.resize(g.n * g.n)
		g.slots.fill(-1)
		grids.append(g)
		most += g.n * g.n * 6 / 10
	_homes.resize(most)
	_kind.resize(most)
	_spot.resize(most)
	_dice.resize(most)
	cards.multimesh = _many(_card(card_paint), most)
	cards.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	cards.custom_aabb = AABB(Vector3(-5000, -100, -5000), Vector3(10000, 300, 10000))
	add_child(cards)
	_load_meshes(plant_paint)
	if Quality.of("shadow_size") == 0:
		_shade = Shadows.new(land)
		add_child(_shade)


## `eye` is a map position. A little in every frame, what is close at once.
func follow(eye: Vector2) -> void:
	var start := Time.get_ticks_usec()
	var jump := eye.distance_to(_set) > 60.0
	for g in grids:
		var base := _base(g, eye)
		if base != g.base:
			if jump:
				_near_first(g, eye)
			if _slide(g, base, start):
				g.base = base
				_set = Vector2(1e9, 0)
	if eye.distance_to(_set) > MOVE:
		_set = eye
		_choose(eye)


## Is everything in its place around this point?
func done(eye: Vector2) -> bool:
	for g in grids:
		if g.base != _base(g, eye):
			return false
	return true


static func _base(g: Grid, eye: Vector2) -> Vector2i:
	return Vector2i((eye / g.gap).round()) - Vector2i.ONE * (g.n / 2)


func shine(sun: Vector3) -> void:
	_sun = sun
	if _shade != null and _shade.multimesh.visible_instance_count > 0:
		_shade.finish(0.10 + 0.34 * smoothstep(-0.05, 0.12, sun.y))


func _near_first(g: Grid, eye: Vector2) -> void:
	var low := Vector2i(((eye - Vector2.ONE * AT_ONCE) / g.gap).floor())
	var top := Vector2i(((eye + Vector2.ONE * AT_ONCE) / g.gap).ceil())
	for y in range(low.y, top.y + 1):
		for x in range(low.x, top.x + 1):
			var i := posmod(y, g.n) * g.n + posmod(x, g.n)
			if g.cells[i] != Vector2i(x, y):
				_renew(g, i, Vector2i(x, y))


## Renews the squares that are not the right ones yet. False if time ran out:
## the next frame goes on with the next row, not from the beginning.
func _slide(g: Grid, base: Vector2i, start: int) -> bool:
	var moved := base - g.base
	var full := absi(moved.x) >= g.n or absi(moved.y) >= g.n
	if g.goal != base:
		g.goal = base
		g.rows = 0
	for y in range(base.y + g.rows, base.y + g.n):
		# Only the rows and the ends of rows that came into sight
		var new_row := full or y < g.base.y or y >= g.base.y + g.n
		var from := base.x if new_row or moved.x < 0 else g.base.x + g.n
		var to := base.x + g.n if new_row or moved.x > 0 else g.base.x
		for x in range(from, to):
			var i := posmod(y, g.n) * g.n + posmod(x, g.n)
			if g.cells[i] != Vector2i(x, y):
				_renew(g, i, Vector2i(x, y))
		g.rows += 1
		if Time.get_ticks_usec() - start > (budget * 4 if full else budget):
			return false
	g.goal = Vector2i(1 << 20, 0)
	return true


func _renew(g: Grid, i: int, cell: Vector2i) -> void:
	g.cells[i] = cell
	var kind := flora.tree(cell.x, cell.y, g.gap) if g.trees else flora.bush(cell.x, cell.y, g.gap)
	var slot := g.slots[i]
	if kind == Flora.NONE or (slot < 0 and used == _homes.size()):
		if slot >= 0: # the last picture takes the free place
			used -= 1
			if slot != used:
				_homes[slot] = _homes[used]
				_kind[slot] = _kind[used]
				_spot[slot] = _spot[used]
				_dice[slot] = _dice[used]
				grids[_homes[slot] & 1].slots[_homes[slot] >> 1] = slot
				_show(slot)
			g.slots[i] = -1
			cards.multimesh.visible_instance_count = used
		return
	if slot < 0:
		slot = used
		used += 1
		g.slots[i] = slot
		_homes[slot] = i << 1 | int(g.trees)
		cards.multimesh.visible_instance_count = used
	_kind[slot] = kind
	_dice[slot] = Color(kind / 13.0, flora.tint, flora.view, 0.0)
	_spot[slot] = Transform3D(Basis(Vector3.UP, flora.turn).scaled(Vector3.ONE * flora.size), flora.ground.spot(flora.pos))
	_show(slot)


func _show(slot: int) -> void:
	var side: float = Flora.KINDS.values()[_kind[slot]]
	var at := _spot[slot]
	cards.multimesh.set_instance_transform(slot, Transform3D(Basis.from_scale(Vector3.ONE * at.basis.y.y * side), at.origin))
	cards.multimesh.set_instance_custom_data(slot, _dice[slot])


## Hands the real meshes to what stands close.
func _choose(eye: Vector2) -> void:
	_card_paint.set_shader_parameter("near_eye", Vector2(eye.x, -eye.y))
	var counts := PackedInt32Array()
	counts.resize(_near.size())
	if _shade != null:
		_shade.begin()
	for g in grids:
		var reach: float = _spend[3] if g.trees else _spend[2]
		var low := Vector2i(((eye - Vector2.ONE * reach) / g.gap).floor())
		var top := Vector2i(((eye + Vector2.ONE * reach) / g.gap).ceil())
		for y in range(low.y, top.y + 1):
			for x in range(low.x, top.x + 1):
				var slot := g.slots[posmod(y, g.n) * g.n + posmod(x, g.n)]
				if slot < 0:
					continue
				var at := _spot[slot]
				var far := Vector2(at.origin.x, -at.origin.z).distance_to(eye)
				if far >= reach:
					continue
				var k := _kind[slot] + (Flora.KINDS.size() if far < _spend[4] else 0)
				var many := _near[k].multimesh
				if counts[k] < many.instance_count:
					many.set_instance_transform(counts[k], at)
					many.set_instance_custom_data(counts[k], _dice[slot])
					counts[k] += 1
				if _shade != null and far < 34.0:
					var wide: float = Flora.KINDS.values()[_kind[slot]] * at.basis.y.y
					_shade.add(Vector2(at.origin.x, -at.origin.z), 0.0, Vector2.ONE * minf(wide * 0.34, 2.4), wide * 0.6, _sun)
	for k in _near.size():
		_near[k].multimesh.visible_instance_count = counts[k]
		_near[k].visible = counts[k] > 0
	if _shade != null:
		_shade.finish(0.10 + 0.34 * smoothstep(-0.05, 0.12, _sun.y))


func _load_meshes(paint: ShaderMaterial) -> void:
	var file: Node = load("res://assets/tabiat/osimlik.glb").instantiate()
	for rich: bool in ([false, true] if _spend[4] > 0.0 else [false]):
		for name: String in Flora.KINDS:
			var mesh: Mesh = file.get_node(name if rich else name + "_yengil").mesh
			mesh.surface_set_material(0, paint)
			var node := MultiMeshInstance3D.new()
			node.multimesh = _many(mesh, [40, 90, 600][Quality.level])
			node.cast_shadow = Quality.cast()
			node.custom_aabb = AABB(Vector3(-5000, -100, -5000), Vector3(10000, 300, 10000))
			node.visible = false
			_near.append(node)
			add_child(node)
	file.free()


static func _many(mesh: Mesh, count: int) -> MultiMesh:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = true
	many.use_colors = true # without it Compatibility loses the colours of the mesh
	many.mesh = mesh
	many.instance_count = count
	for i in count:
		many.set_instance_color(i, Color.WHITE)
	many.visible_instance_count = 0
	return many


## A picture one metre high and wide.
static func _card(paint: Material) -> ArrayMesh:
	var parts := []
	parts.resize(Mesh.ARRAY_MAX)
	parts[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3(-0.5, 0, 0), Vector3(0.5, 0, 0), Vector3(0.5, 1, 0), Vector3(-0.5, 1, 0)])
	parts[Mesh.ARRAY_TEX_UV] = PackedVector2Array([Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)])
	parts[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 0, 2, 3])
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, parts)
	mesh.surface_set_material(0, paint)
	return mesh
