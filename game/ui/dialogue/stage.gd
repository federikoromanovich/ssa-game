extends Node3D

const PORTRAIT_LAYER := 32

@onready var camera: Camera3D = $Camera3D
@onready var rest := camera.position
var elapsed := 0.0


func _ready() -> void:
	# Leave the quay's light masks intact. Only Sus receives the two portrait lights.
	for mesh: MeshInstance3D in $Sus.find_children("*", "MeshInstance3D", true, false):
		mesh.layers |= PORTRAIT_LAYER


func _process(delta: float) -> void:
	elapsed += delta
	var drift := Vector3(0.009 * sin(elapsed * 0.66), 0.004 * sin(elapsed), 0)
	camera.position = rest if PauseMenu.state.reduced_motion else rest + camera.basis * drift
