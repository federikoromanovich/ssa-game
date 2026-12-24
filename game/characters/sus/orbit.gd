extends Node3D
## Positive Z is behind the actor at yaw zero. Distances are in metres.

const PORTRAIT := 0.53
const WIDE := 6.0
const DRAG := MOUSE_BUTTON_MASK_LEFT | MOUSE_BUTTON_MASK_RIGHT

var yaw: float = 0.0
var pitch: float = -0.17
var distance: float = 3.65
var sitting: float = 0.0
var running: float = 0.0
var camera := Camera3D.new()

var _zoom: float
var _speed_blend := 0.0
var _arm: float
var _tight := 0.0
var _probe := PhysicsShapeQueryParameters3D.new()

func _ready() -> void:
	var sphere := SphereShape3D.new()
	sphere.radius = 0.075
	_probe.shape = sphere
	ignore_body(get_parent())
	_zoom = clampf(distance, PORTRAIT, WIDE)
	_arm = _zoom
	camera.name = "Camera3D"
	camera.near = 0.025
	add_child(camera)
	camera.make_current()
	camera.rotation = Vector3(pitch, yaw, 0)
	camera.position = Vector3.UP * 1.16 + camera.basis.z * _zoom

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and event.button_mask & DRAG:
		yaw -= event.screen_relative.x * 0.0038
		pitch = clampf(pitch - event.screen_relative.y * 0.0038, -1.12, 0.45)
	elif event is InputEventMouseButton and event.pressed:
		match event.button_index:
			MOUSE_BUTTON_WHEEL_UP: distance *= pow(0.80, event.factor)
			MOUSE_BUTTON_WHEEL_DOWN: distance *= pow(1.25, event.factor)
			_: return
	elif event is InputEventMagnifyGesture and event.factor > 0.0:
		distance /= event.factor
	elif event is InputEventPanGesture:
		if absf(event.delta.y) > absf(event.delta.x):
			distance *= exp(0.04 * event.delta.y)
		else:
			yaw -= event.delta.x * 0.045
	else:
		return
	distance = clampf(distance, PORTRAIT, WIDE)
	get_viewport().set_input_as_handled()

func reset_obstacles() -> void:
	_probe.exclude = [get_parent().get_rid()]
	_tight = 0.
	_arm = 3.65
	_zoom = _arm

func ignore_body(body: CollisionObject3D) -> void:
	var excluded := _probe.exclude
	excluded.append(body.get_rid())
	_probe.exclude = excluded

func _clearance(pivot: Vector3, direction: Vector3) -> float:
	_probe.transform = Transform3D(Basis.IDENTITY, pivot)
	_probe.motion = direction * _zoom
	var sweep := get_world_3d().direct_space_state.cast_motion(_probe)
	return _zoom * sweep[0]

func _physics_process(delta: float) -> void:
	_zoom = lerpf(_zoom, clampf(distance, PORTRAIT, WIDE), 1.0 - exp(-13.0 * delta))
	_speed_blend = lerpf(_speed_blend, running, 1.0 - exp(-5.0 * delta))
	var portrait := 1.0 - smoothstep(PORTRAIT, 2.85, _zoom)
	var height := lerpf(1.16, 1.71, portrait) - sitting * lerpf(0.28, 0.39, portrait)
	var pivot := global_position + Vector3.UP * height
	# The quay's invisible barriers share a body with its ground plane.
	var tilt := minf(pitch, asin(minf(1.0, (height - 0.12) / _zoom)))
	var horizontal := Basis(Vector3.UP, yaw)
	var frame := horizontal * Basis(Vector3.RIGHT, tilt)
	var available := _clearance(pivot, frame.z)

	# Rise above the actor instead of pushing the view inside his shoulders.
	# Measure the original sight line first so the correction stays stable.
	var pressure := 1.0 - smoothstep(0.2, minf(_zoom, 1.75), available)
	_tight = maxf(pressure, _tight * exp(-8.0 * delta))
	if _tight > 0.001:
		pivot.y += 0.34 * _tight * (1.0 - portrait)
		frame = horizontal * Basis(Vector3.RIGHT, lerpf(tilt, -1.32, _tight))
		available = _clearance(pivot, frame.z)
	_arm = minf(available, lerpf(_arm, available, 1.0 - exp(-8.0 * delta)))
	camera.fov = lerpf(48.0 + 4.0 * _speed_blend, 42.0, portrait) + 10.0 * _tight
	camera.global_transform = Transform3D(frame, pivot + frame.z * _arm)
