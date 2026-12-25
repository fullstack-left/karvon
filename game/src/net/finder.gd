class_name Finder
extends RefCounted
## Finds rooms on the same Wi-Fi without anybody typing an address. Many
## telephones swallow broadcasts, so the one who looks knocks at every door of
## the street (254 tiny letters), and a host answers only the one who asked.

signal found(room: Dictionary) # {address, port, name, mode, count, most}

const PORT := 41449
const KNOCK := "KARVON?1"
const ANSWER := "KARVON!1"
const PAUSE := 1.6 # seconds between two walks down the street
const STEP := 32 # doors in one frame

var _ear := PacketPeerUDP.new()
var _answer := Callable() # for the host: what he says of his room
var _doors: Array = []
var _wait := 0.0


## The host listens at the door. `about` returns the room as a dictionary.
func listen(about: Callable) -> bool:
	_answer = about
	for port in range(PORT, PORT + 4):
		if _ear.bind(port) == OK:
			return true
	return false


func seek() -> bool:
	_ear.set_broadcast_enabled(true)
	return _ear.bind(0) == OK


func poll(delta: float) -> void:
	while _ear.get_available_packet_count() > 0:
		var letter := _ear.get_packet()
		var from := _ear.get_packet_ip()
		var port := _ear.get_packet_port()
		if letter.size() > 600:
			continue
		var text := letter.get_string_from_utf8()
		if _answer.is_valid():
			if text == KNOCK and from != "":
				_ear.set_dest_address(from, port)
				_ear.put_packet((ANSWER + JSON.stringify(_answer.call())).to_utf8_buffer())
		elif text.begins_with(ANSWER):
			var room: Variant = JSON.parse_string(text.substr(ANSWER.length()))
			if room is Dictionary and room.has("port"):
				found.emit({"address": from, "port": int(room.port), "name": str(room.get("name", "")).left(20), "mode": str(room.get("mode", "")),
						"count": int(room.get("count", 1)), "most": int(room.get("most", 4))})
	if _answer.is_valid():
		return
	_wait -= delta
	if _doors.is_empty() and _wait <= 0.0:
		_wait = PAUSE
		_doors = _street()
	for i in mini(STEP, _doors.size()):
		var door: String = _doors.pop_back()
		for port in range(PORT, PORT + (4 if door == "127.0.0.1" else 1)):
			_ear.set_dest_address(door, port)
			_ear.put_packet(KNOCK.to_utf8_buffer())


## Every address that may be a neighbour's.
static func _street() -> Array:
	var list := ["255.255.255.255", "127.0.0.1"]
	for mine in addresses():
		var street := mine.get_slice(".", 0) + "." + mine.get_slice(".", 1) + "." + mine.get_slice(".", 2) + "."
		for i in range(1, 255):
			if street + str(i) != mine:
				list.append(street + str(i))
	return list


## The addresses of this telephone at home: 192.168.x.x, 10.x.x.x, 172.16-31.x.x.
static func addresses() -> Array[String]:
	var list: Array[String] = []
	for a in IP.get_local_addresses():
		var p := a.split(".")
		if p.size() == 4 and (a.begins_with("192.168.") or a.begins_with("10.") or p[0] == "172" and int(p[1]) >= 16 and int(p[1]) < 32) and not a in list:
			list.append(a)
	return list


func close() -> void:
	_ear.close()
