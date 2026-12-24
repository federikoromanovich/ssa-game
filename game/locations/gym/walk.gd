extends CharacterBody3D

const WALK_SPEED := 2.45
const ACCELERATION := 16.0
const RADIANS_PER_PIXEL := 0.003
const PITCH_LIMIT := deg_to_rad(85.0)

@onready var camera: Camera3D = $Camera3D


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		var turn: Vector2 = event.screen_relative * RADIANS_PER_PIXEL
		rotate_y(-turn.x)
		camera.rotation.x = clampf(camera.rotation.x - turn.y, -PITCH_LIMIT, PITCH_LIMIT)


func _physics_process(delta: float) -> void:
	var input := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	var direction := basis * Vector3(input.x, 0.0, input.y)
	var flat := Vector2(velocity.x, velocity.z)
	flat = flat.move_toward(Vector2(direction.x, direction.z) * WALK_SPEED, ACCELERATION * delta)
	velocity.x = flat.x
	velocity.z = flat.y
	if not is_on_floor():
		velocity += get_gravity() * delta
	move_and_slide()
