class_name Link
extends RefCounted
## A wire between telephones: whoever opens a room is number 1, the others get
## numbers from him. Over the same Wi-Fi (LanLink), or through a server that
## only passes letters on (RelayLink). Everything above it is the same.

signal joined(id: int) # to the host: somebody has come; to a guest: 1, he is in
signal left(id: int) # 1 for a guest: the host is gone
signal got(from: int, what: Variant)

var host := false
var me := 0


## Call in every frame.
func poll() -> void:
	pass


## `to` 0 is everybody else. `sure`: it must arrive, and in this order.
func send(_to: int, _what: Variant, _sure := true) -> void:
	pass


func kick(_id: int) -> void:
	pass


func close() -> void:
	pass


## A letter from outside is only ever plain data, and never long.
static func read(bytes: PackedByteArray) -> Variant:
	if bytes.size() < 8 or bytes.size() > 16000 or bytes.decode_u32(0) != TYPE_ARRAY:
		return null
	return bytes_to_var(bytes) # never objects: those are not decoded by it


# --- the same Wi-Fi -----------------------------------------------------------

class LanLink:
	extends Link

	const PORT := 41450
	const MOST := 7

	var peer := ENetMultiplayerPeer.new()
	var _up := false

	## Returns "" or why it did not work.
	func open() -> bool:
		host = true
		me = 1
		for port in range(PORT, PORT + 4): # another room on the same telephone, or a test
			if peer.create_server(port, MOST) == OK:
				used = port
				_wire()
				_up = true
				return true
		return false

	var used := PORT

	func join(address: String, port := PORT) -> bool:
		if peer.create_client(address, port) != OK:
			return false
		me = peer.get_unique_id()
		_wire()
		return true

	func _wire() -> void:
		peer.peer_connected.connect(_come)
		peer.peer_disconnected.connect(_go)

	func _come(id: int) -> void:
		if host or id == 1:
			_up = true
			var wire := peer.get_peer(id)
			if wire:
				wire.set_timeout(32, 2500, 6000) # who is silent so long has gone
			joined.emit(id)

	func _go(id: int) -> void:
		if host or id == 1:
			left.emit(id)

	func poll() -> void:
		if peer.get_connection_status() == MultiplayerPeer.CONNECTION_DISCONNECTED:
			if _up or not host:
				_up = false
				left.emit(1)
			return
		peer.poll()
		while peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED and peer.get_available_packet_count() > 0:
			var from := peer.get_packet_peer()
			var what: Variant = Link.read(peer.get_packet())
			if what != null and (host or from == 1):
				got.emit(from, what)

	func send(to: int, what: Variant, sure := true) -> void:
		if peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
			return
		if host and to != 0 and peer.get_peer(to) == null:
			return
		peer.set_target_peer(to if host else 1)
		peer.transfer_mode = MultiplayerPeer.TRANSFER_MODE_RELIABLE if sure else MultiplayerPeer.TRANSFER_MODE_UNRELIABLE_ORDERED
		peer.transfer_channel = 1 if sure else 2
		peer.put_packet(var_to_bytes(what))

	func kick(id: int) -> void:
		if host:
			peer.disconnect_peer(id)

	func close() -> void:
		_up = false
		peer.close()


# --- through a server ---------------------------------------------------------

## server/vositachi.py: the first letter opens a room or names one, from then on
## every letter is [to or from, the rest].
class RelayLink:
	extends Link

	signal room(code: String) # the host learns what to tell his friends
	signal refused(why: String)

	var socket := WebSocketPeer.new()
	var _hello := []
	var _said := false
	var _over := false

	func open(url: String) -> bool:
		host = true
		me = 1
		_hello = ["och"]
		return socket.connect_to_url(url) == OK

	func join(url: String, code: String) -> bool:
		_hello = ["kir", code.strip_edges().to_upper()]
		return socket.connect_to_url(url) == OK

	func poll() -> void:
		socket.poll()
		if _over:
			return
		var state := socket.get_ready_state()
		if state == WebSocketPeer.STATE_OPEN and not _said:
			_said = true
			socket.set_no_delay(true)
			socket.send_text(JSON.stringify(_hello))
		while not _over and socket.get_available_packet_count() > 0: # the last word may come with the door closing
			var bytes := socket.get_packet()
			if socket.was_string_packet():
				_note(bytes.get_string_from_utf8())
			elif bytes.size() > 4:
				var what: Variant = Link.read(bytes.slice(4))
				if what != null:
					got.emit(bytes.decode_u32(0), what)
		if state == WebSocketPeer.STATE_CLOSED and not _over:
			_over = true
			if me != 0 and not host:
				left.emit(1)
			else:
				refused.emit(socket.get_close_reason() if socket.get_close_reason() in ["topilmadi", "tola"] else "aloqa")

	func _note(text: String) -> void:
		var n: Variant = JSON.parse_string(text)
		if not n is Array or n.is_empty():
			return
		match str(n[0]):
			"xona": room.emit(str(n[1]))
			"keldi": joined.emit(int(n[1]))
			"kirding":
				me = int(n[1])
				joined.emit(1)
			"ketdi": left.emit(int(n[1]))
			_: pass

	func send(to: int, what: Variant, _sure := true) -> void:
		if socket.get_ready_state() != WebSocketPeer.STATE_OPEN:
			return
		var bytes := PackedByteArray()
		bytes.resize(4)
		bytes.encode_u32(0, to if host else 1)
		bytes.append_array(var_to_bytes(what))
		socket.send(bytes)

	func kick(id: int) -> void:
		if host and socket.get_ready_state() == WebSocketPeer.STATE_OPEN:
			socket.send_text(JSON.stringify(["haydash", id]))

	func close() -> void:
		_over = true
		socket.close()
