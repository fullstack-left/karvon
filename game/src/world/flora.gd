class_name Flora
extends RefCounted
## What grows where: the same spot always gives the same plant, so a tree seen
## on the way out still stands there on the way back. No drawing here.
## After the real land: Qizilqum with white and black saxaul and juzgun,
## Qarnob with camel thorn and harmala, the Zarafshan with its tugai of willow,
## oleaster and poplar, mulberries and poplars in rows along the fields.

## The order of karta.png and osimlik.glb. The number is the side of its picture, metres.
const KINDS := {
	"oq_saksovul": 4.4, "qora_saksovul": 5.6, "quruq_saksovul": 3.6, "juzgun": 2.4, "yulgun": 3.4, "yantoq": 1.2,
	"isiriq": 1.1, "qamish": 3.4, "terak": 14.0, "tut": 6.6, "tol": 7.6, "jiyda": 6.2, "turangil": 9.0,
}
enum { WHITE, BLACK, DRY, JUZGUN, TAMARISK, THORN, HARMALA, REED, POPLAR, MULBERRY, WILLOW, OLEASTER, TURANGA }
const NONE := -1
const CLEAR := 0.04 # of the road mark: nothing grows on roads and trodden ground
const FIELD := Vector2i(11, 8) # trees along the edges of fields, in squares of the tree grid
const BUILT := "res://data/binolar.bin" # made by tools/joylar.gd
const LOT := 64.0 # buildings are looked up by squares of this size

var ground: Ground
var pos := Vector2.ZERO # the answer: map position, metres, size, direction and two dice
var size := 1.0
var turn := 0.0
var tint := 0.0
var view := 0.0
var _kinds: PackedByteArray # clay..gravel, from yer_tur.png
var _noise: PackedByteArray
var _built := {} # square -> [[at, radius], ...]


func _init(land: Ground) -> void:
	ground = land
	var picture: Image = load("res://assets/tabiat/yer_tur.png").get_image()
	if picture != null and picture.get_size() == Vector2i(land.wide, land.tall):
		picture.convert(Image.FORMAT_RGBA8)
		_kinds = picture.get_data()
	var noise := Terrain.grain().get_image()
	noise.clear_mipmaps()
	noise.convert(Image.FORMAT_L8)
	_noise = noise.get_data()
	var circles := FileAccess.get_file_as_bytes(BUILT).to_float32_array()
	for i in range(0, circles.size(), 3):
		keep_clear(Vector2(circles[i], circles[i + 1]), circles[i + 2])


## Keeps plants out of the buildings.
func keep_clear(at: Vector2, radius: float) -> void:
	var low := Vector2i(((at - Vector2.ONE * radius) / LOT).floor())
	var top := Vector2i(((at + Vector2.ONE * radius) / LOT).floor())
	for y in range(low.y, top.y + 1):
		for x in range(low.x, top.x + 1):
			if not _built.has(Vector2i(x, y)):
				_built[Vector2i(x, y)] = []
			_built[Vector2i(x, y)].append([at, radius])


## A bush in square (x, y) of a grid of `gap` metres, or NONE.
func bush(x: int, y: int, gap: float) -> int:
	var h := _hash(x, y, 7)
	var dice := (h >> 16 & 255) / 255.0
	pos = Vector2(x + 0.05 + (h & 255) / 283.0, y + 0.05 + (h >> 8 & 255) / 283.0) * gap
	var i := _cell(pos)
	var road := ground.marks[i] / 255.0
	if road > CLEAR:
		return NONE
	var green := ground.marks[i + 1] / 255.0
	var bank := ground.marks[i + 2] / 255.0
	var top := ground.marks[i + 3] / 255.0
	var soil := _kinds[i + 1] / 255.0 if not _kinds.is_empty() else 0.5
	var clump := _slow(pos, 1.35)
	var pick := (h >> 24 & 255) / 255.0
	var kind := NONE
	if bank > 0.12:
		if bank < 0.93 and dice < 0.35 + 0.65 * smoothstep(0.40, 0.55, clump):
			kind = REED if pick < 0.75 else TAMARISK
	elif soil < 0.36:
		kind = TAMARISK if soil > 0.2 and dice < 0.15 else NONE
	elif green < 0.055:
		if dice > lerpf(0.10, 0.85, smoothstep(0.40, 0.62, clump)) * (0.45 if top > 0.72 else 1.0):
			return NONE
		if top < 0.42:
			kind = BLACK if pick < 0.48 else (JUZGUN if pick < 0.68 else (WHITE if pick < 0.86 else (DRY if pick < 0.93 else TAMARISK)))
		else:
			kind = WHITE if pick < 0.40 else (JUZGUN if pick < 0.86 else (THORN if pick < 0.95 else DRY))
	elif green < 0.34:
		if dice > lerpf(0.10, 0.62, smoothstep(0.42, 0.60, clump)):
			return NONE
		kind = THORN if pick < 0.46 else (HARMALA if pick < 0.78 else (JUZGUN if pick < 0.86 else (BLACK if pick < 0.93 else TAMARISK)))
	else:
		if dice > lerpf(0.05, 0.42, smoothstep(0.45, 0.62, clump)):
			return NONE
		kind = TAMARISK if green > 0.8 and pick < 0.55 else (THORN if pick < 0.7 else HARMALA)
	return kind if kind != NONE and _stands(h, 0.40) else NONE


## A tree in square (x, y): tugai by the river, rows along the fields.
func tree(x: int, y: int, gap: float) -> int:
	var h := _hash(x, y, 3)
	pos = Vector2(x + 0.5, y + 0.5) * gap
	var i := _cell(pos)
	var green := ground.marks[i + 1] / 255.0
	if green < 0.32 or ground.marks[i] / 255.0 > CLEAR or ground.marks[i + 2] > 40:
		return NONE
	var dice := (h >> 16 & 255) / 255.0
	var pick := (h >> 24 & 255) / 255.0
	var kind := NONE
	var loose := 0.8
	if green > 0.80 and dice < lerpf(0.05, 0.72, smoothstep(0.48, 0.58, _slow(pos, 0.9))):
		kind = WILLOW if pick < 0.34 else (OLEASTER if pick < 0.68 else TURANGA)
	else:
		var field := Vector2i(floori(float(x) / FIELD.x), floori(float(y) / FIELD.y))
		var along := posmod(x, FIELD.x) == 0
		var across := posmod(y, FIELD.y) == 0
		if along or across:
			var row := _hash(field.x, field.y, 11 if along else 13)
			if row & 255 < 100 and dice < 0.86:
				kind = POPLAR if row >> 8 & 255 < 140 else (MULBERRY if row >> 8 & 255 < 225 else WILLOW)
				loose = 0.14
		elif dice < 0.012:
			kind = [MULBERRY, OLEASTER, WILLOW][h >> 24 & 1]
	if kind == NONE:
		return NONE
	pos += Vector2((h & 255) / 255.0 - 0.5, (h >> 8 & 255) / 255.0 - 0.5) * gap * loose
	return kind if _stands(h, 0.45) else NONE


## A stone in square (x, y): thick on gravel and slopes, rare on sand, none on fields.
func stone(x: int, y: int, gap: float) -> bool:
	var h := _hash(x, y, 5)
	pos = Vector2(x + (h & 255) / 256.0, y + (h >> 8 & 255) / 256.0) * gap
	var i := _cell(pos)
	if ground.marks[i] / 255.0 > 0.12 or ground.marks[i + 2] > 60:
		return false
	var soil := _kinds[i + 1] / 255.0 if not _kinds.is_empty() else 0.5
	var steep := ground.slope(pos).length()
	var much := 0.03 + 0.5 * smoothstep(0.55, 0.8, soil) + 0.5 * smoothstep(0.10, 0.30, steep) * smoothstep(0.03, 0.1, ground.marks[i + 1] / 255.0)
	much *= lerpf(0.25, 1.6, smoothstep(0.42, 0.62, _slow(pos, 1.1))) * (1.0 - 0.8 * smoothstep(0.35, 0.6, ground.marks[i + 1] / 255.0))
	return (h >> 16 & 255) / 255.0 < much and _stands(h, 0.8)


## Not in a wall and not on a cliff; fills in what is the same for all.
func _stands(h: int, steep: float) -> bool:
	if ground.height(pos) < Ground.WATER + 0.12 or ground.slope(pos).length() > steep:
		return false
	for house: Array in _built.get(Vector2i((pos / LOT).floor()), []):
		if pos.distance_squared_to(house[0]) < house[1] * house[1]:
			return false
	turn = (h >> 5 & 255) / 255.0 * TAU
	tint = (h >> 11 & 255) / 255.0
	view = (h >> 19 & 255) / 255.0
	size = 0.72 + 0.55 * (h >> 13 & 255) / 255.0
	return true


func _cell(at: Vector2) -> int:
	var x := clampi(roundi((at.x - ground.start.x) / ground.step), 0, ground.wide - 1)
	var y := clampi(roundi((at.y - ground.start.y) / ground.step), 0, ground.tall - 1)
	return (y * ground.wide + x) * 4


## Slow noise 0..1: plants stand in groups.
func _slow(at: Vector2, metres: float) -> float:
	return _noise[posmod(floori(at.y / metres), 256) * 256 + posmod(floori(at.x / metres), 256)] / 255.0


static func _hash(x: int, y: int, salt: int) -> int:
	var h := (x * 374761393 + y * 668265263 + salt * 1442695041) & 0xffffffff
	h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
	return h ^ (h >> 16)
