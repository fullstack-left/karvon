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
var caravan: Caravan
var stage: Stage
var shadows := Shadows.new(ground)
var rig: CameraRig
var riding := false
var edge_storm := 0.0 # near the end of the open land
var still := false # the camera stands where a scene has put it


func _init(map: Dictionary) -> void:
	rider = Rider.new(ground, map.edge)
	rider.gallop = false
	rig = CameraRig.new(rider)
	caravan = Caravan.new(ground, rider.model)
	stage = Stage.new(self)
	for node: Node in [heaven, terrain, storm, rider, caravan, rig, stage, shadows]:
		add_child(node)


## A fixed view for the menu and for scenes. `turn` is pitch and yaw.
func look(from: Vector3, turn: Vector2, angle: float) -> void:
	still = true
	rig.camera.position = from
	rig.camera.rotation = Vector3(turn.x, turn.y, 0)
	rig.camera.fov = angle


## Back behind the caravan.
func unlook() -> void:
	still = false
	rig.camera.fov = 60.0
	rig.reset()


func put(place: Vector2, way: float) -> void:
	stage.clear()
	still = false
	rig.camera.fov = 60.0
	rider.put(place, way)
	caravan.gather(place, way)
	rig.reset()
	_follow(0.0)


func _process(delta: float) -> void:
	if riding:
		clock.step(delta)
		rider.step(delta)
	if not still:
		rig.step(delta)
	_follow(delta)
	caravan.step(delta, rider.place, rider.speed if riding else 0.0, rig.camera.position)
	_shade()


func _follow(delta: float) -> void:
	terrain.follow(rider.place)
	storm.step(delta if riding else 0.0, rig.camera.position, heaven.env.fog_light_color)
	heaven.storm = maxf(storm.strength, edge_storm)
	heaven.update(rig.camera.position)


func _shade() -> void:
	var sun := clock.sun()
	shadows.begin()
	shadows.add(rider.place, rider.heading, Vector2(1.45, 0.62), 1.7, sun)
	for i in caravan.camels.size():
		var c := caravan.camels[i]
		if c.position.distance_squared_to(rig.camera.position) < 3600.0:
			shadows.add(caravan.places[i], c.rotation.y + PI / 2.0, Vector2(1.45, 0.62), 1.7, sun)
	for p: Person in stage.cast.values() + stage.gang + stage.guards:
		if p.visible and stage.fire == null:
			shadows.add(Vector2(p.position.x, -p.position.z), p.rotation.y + PI / 2.0, Vector2(0.34, 0.3), 1.6, sun)
	shadows.finish(0.42 * smoothstep(-0.05, 0.12, sun.y) * (1.0 - heaven.storm) + 0.16)
