class_name Ground
extends RefCounted
## The land under the feet: height and marks of every point, read from
## data/yer.bin (made by scripts/yer.py, one sample every 4 metres).
## The same numbers go to the graphics chip as textures, so what you see and
## what you stand on cannot differ. Positions are map ones: x east, y north.

const FILE := "res://data/yer.bin"
const WATER := -1.0 # level of both rivers

var start := Vector2.ZERO # the south-west corner
var step := 4.0
var wide := 0
var tall := 0
var heights: PackedByteArray # half floats, metres
var marks: PackedByteArray # road, green, river bank, hollow..crest


static func load_file() -> Ground:
	var g := Ground.new()
	var file := FileAccess.open(FILE, FileAccess.READ)
	file.seek(12) # "YER1" and the mark of the map it was made from
	var x := file.get_32()
	var y := file.get_32()
	g.start = Vector2(_signed(x), _signed(y))
	g.step = file.get_32()
	g.wide = file.get_32()
	g.tall = file.get_32()
	var count := g.wide * g.tall
	var raw := file.get_buffer(file.get_length() - file.get_position()) \
			.decompress(count * 6, FileAccess.COMPRESSION_DEFLATE)
	g.heights = raw.slice(0, count * 2)
	g.marks = raw.slice(count * 2)
	return g


func height(pos: Vector2) -> float:
	var at := _cell(pos)
	var i := (int(at.y) * wide + int(at.x)) * 2
	var part := at - at.floor()
	var south := lerpf(heights.decode_half(i), heights.decode_half(i + 2), part.x)
	i += wide * 2
	var north := lerpf(heights.decode_half(i), heights.decode_half(i + 2), part.x)
	return lerpf(south, north, part.y)


## The steepest way up, metres per metre.
func slope(pos: Vector2) -> Vector2:
	return Vector2(
		height(pos + Vector2(step, 0)) - height(pos - Vector2(step, 0)),
		height(pos + Vector2(0, step)) - height(pos - Vector2(0, step))
	) / (step * 2.0)


## 0..1 each: r road, g green, b river bank, a crest (1) or hollow (0).
func mark(pos: Vector2) -> Color:
	var at := _cell(pos).round()
	var i := (int(at.y) * wide + int(at.x)) * 4
	return Color8(marks[i], marks[i + 1], marks[i + 2], marks[i + 3])


## Where a map position is in the 3D world: north is -z.
func spot(pos: Vector2) -> Vector3:
	return Vector3(pos.x, height(pos), -pos.y)


static func flat(point: Vector3) -> Vector2:
	return Vector2(point.x, -point.z)


func height_picture() -> ImageTexture:
	return ImageTexture.create_from_image(Image.create_from_data(wide, tall, false, Image.FORMAT_RH, heights))


func mark_picture() -> ImageTexture:
	return ImageTexture.create_from_image(Image.create_from_data(wide, tall, false, Image.FORMAT_RGBA8, marks))


func _cell(pos: Vector2) -> Vector2:
	return ((pos - start) / step).clamp(Vector2.ZERO, Vector2(wide - 2, tall - 2) + Vector2(0.999, 0.999))


static func _signed(value: int) -> int:
	return value - 0x100000000 if value >= 0x80000000 else value
