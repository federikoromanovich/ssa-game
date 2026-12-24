extends Node3D

const LOCATIONS := [
	"res://locations/embankment/quay.tscn",
	"res://locations/gym/hall.tscn",
	"res://locations/foodcourt/restaurant.tscn"
]
const SPAWN := [Vector3(1.38,.01,20.7),Vector3(-1.9,.01,.5),Vector3(-1.86,.01,2.4)]
@onready var player := $Player
var level: Node3D
var hints := preload("hints.gd").new()

func _ready() -> void:
	var overlay := CanvasLayer.new()
	add_child(overlay)
	overlay.add_child(hints)
	visit(0)

func _process(_delta: float) -> void:
	hints.caption = player.action.caption

func _unhandled_key_input(event: InputEvent) -> void:
	if not event.pressed or event.echo:
		return
	match event.physical_keycode:
		KEY_H: hints.toggle_help()
		KEY_1,KEY_2,KEY_3:
			visit.call_deferred(event.physical_keycode-KEY_1)

func visit(index: int) -> void:
	if level:
		level.free()
	hints.arrive(index)
	player.orbit.reset_obstacles()
	level = load(LOCATIONS[index]).instantiate()
	add_child(level)
	player.place(SPAWN[index],0.)
	player.action = preload("interaction.gd").new()
	player.action.setup(level)
	if index==2:
		level.visitor_target = player
	if index==0:
		player.orbit.ignore_body(level.get_node("Bounds/Walkway"))
