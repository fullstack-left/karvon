extends Node3D
## The open world: ground, sky, time, the rider and the camera behind.
## A new journey starts at the gate of Samarqand, on the Sand road.

var map: Dictionary = Karvon.load_world().map
var ground := Ground.load_file()
var terrain := Terrain.new(ground)
var clock := Clock.new()
var heaven := Heaven.new(clock)
var storm := Storm.new()
var rider := Rider.new(ground, map.edge)
var rig := CameraRig.new(rider)
var touch := Touch.new(rider, rig)


func _ready() -> void:
	add_child(heaven)
	add_child(terrain)
	add_child(storm)
	add_child(rider)
	add_child(rig)
	var glass := CanvasLayer.new()
	glass.add_child(touch)
	add_child(glass)
	var way := Land.path(map, "qum_yoli", "samarqand")
	rider.put(Land.point(way, 260.0), (Land.point(way, 300.0) - Land.point(way, 260.0)).angle())
	rider.model.add_child(_stand_in())
	rig.reset()
	terrain.follow(rider.place)


func _process(delta: float) -> void:
	clock.step(delta)
	rider.step(delta)
	rig.step(delta)
	terrain.follow(rider.place)
	storm.step(delta, rig.camera.position, heaven.env.fog_light_color)
	heaven.storm = storm.strength
	heaven.update(rig.camera.position)


## Shows where the rider is until the camel of task 2.4 arrives.
func _stand_in() -> Node3D:
	var node := Node3D.new()
	for part: Array in [[Vector3(0, 1.5, 0), Vector3(0.7, 0.8, 2.0)], [Vector3(0, 2.2, -1.3), Vector3(0.3, 0.9, 0.3)], [Vector3(0, 2.4, 0), Vector3(0.45, 1.1, 0.35)]]:
		var piece := MeshInstance3D.new()
		var box := BoxMesh.new()
		box.size = part[1]
		piece.mesh = box
		piece.position = part[0]
		node.add_child(piece)
	return node
