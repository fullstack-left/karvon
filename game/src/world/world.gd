class_name World
extends Node3D
## The open land: ground, sky, storm, the caravan and the camera behind it.
## It moves only while `riding`; what the ride means is up to Journey.

var ground := Ground.load_file()
var terrain := Terrain.new(ground)
var clock := Clock.new()
var heaven := Heaven.new(clock)
var storm := Storm.new()
var rider: Rider
var rig: CameraRig
var riding := false
var edge_storm := 0.0 # near the end of the open land
var still := false # the camera stands where a scene has put it


func _init(map: Dictionary) -> void:
	rider = Rider.new(ground, map.edge)
	rider.gallop = false
	rig = CameraRig.new(rider)
	for node: Node in [heaven, terrain, storm, rider, rig]:
		add_child(node)
	rider.model.add_child(_stand_in())


## A fixed view for the menu and for scenes. `turn` is pitch and yaw.
func look(from: Vector3, turn: Vector2, angle: float) -> void:
	still = true
	rig.camera.position = from
	rig.camera.rotation = Vector3(turn.x, turn.y, 0)
	rig.camera.fov = angle


func put(place: Vector2, way: float) -> void:
	still = false
	rig.camera.fov = 60.0
	rider.put(place, way)
	rig.reset()
	_follow(0.0)


func _process(delta: float) -> void:
	if riding:
		clock.step(delta)
		rider.step(delta)
	if not still:
		rig.step(delta)
	_follow(delta)


func _follow(delta: float) -> void:
	terrain.follow(rider.place)
	storm.step(delta if riding else 0.0, rig.camera.position, heaven.env.fog_light_color)
	heaven.storm = maxf(storm.strength, edge_storm)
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
