extends SceneTree

var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, label: String) -> void:
	if not ok:
		failures += 1
		printerr("FAIL ", label)

func run() -> void:
	var script := load("res://characters/sus/orbit.gd") as GDScript
	if not script or not script.can_instantiate():
		quit(1)
		return
	var player := CharacterBody3D.new()
	root.add_child(player)
	var orbit = script.new()
	player.add_child(orbit)
	for tick in 5:
		await physics_frame
	var camera := root.get_camera_3d()
	if not camera:
		printerr("FAIL No current camera")
		quit(1)
		return
	check(camera.global_position.z > 2.5, "Starts looking towards -Z")
	for height in [0.0, 1.86]:
		check(camera.is_position_in_frustum(Vector3(0, height, 0)), "Full height visible")
	orbit.yaw = PI
	orbit.distance = 0.53
	for tick in 60:
		await physics_frame
	check(camera.global_position.z < -0.4 and camera.global_position.z > -0.7,
		"Portrait from opposite side of actor")
	var eyes := camera.unproject_position(Vector3(0, 1.73, -0.10))
	var viewport_size := root.get_visible_rect().size
	check((eyes / viewport_size).distance_to(Vector2(0.5, 0.45)) < 0.15,
		"Eyes near center of portrait")
	orbit.distance = 3.65
	orbit.yaw = 0.0
	var gym = load("res://locations/gym/hall.tscn").instantiate()
	root.add_child(gym)
	player.position = Vector3(1.0, 0, 4.7)
	for tick in 60:
		await physics_frame
	check(camera.global_position.z < 4.98, "Camera stays inside the gym")
	check(camera.global_position.y > 1.99, "Raised above head when backed against a wall")
	player.position.z = 0.0
	await physics_frame
	await physics_frame
	check(camera.global_position.z < 2.8, "No snap to full distance when a wall clears")
	for tick in 60:
		await physics_frame
	check(camera.global_position.z > 3.2, "Distance recovers after leaving wall")
	gym.free()
	var quay = load("res://locations/embankment/bounds.tscn").instantiate()
	root.add_child(quay)
	orbit.ignore_body(quay.get_node("Walkway"))
	player.position.z = 24.7
	for tick in 10:
		await physics_frame
	check(camera.global_position.z > 27, "Invisible barriers leave camera free")
	var drag := InputEventMouseMotion.new()
	drag.button_mask = MOUSE_BUTTON_MASK_LEFT
	drag.relative = Vector2(260, -200)
	drag.screen_relative = drag.relative
	root.push_input(drag)
	var wheel := InputEventMouseButton.new()
	wheel.pressed = true
	wheel.button_index = MOUSE_BUTTON_WHEEL_UP
	root.push_input(wheel)
	check(orbit.yaw < -0.5 and orbit.distance < 3.6, "Orbit and zoom from mouse")
	for tick in 30:
		await physics_frame
	check(camera.global_position.y > 0.1, "Camera above deck")
	paused = true
	var zoom_before: float = orbit.distance
	root.push_input(wheel)
	check(is_equal_approx(orbit.distance, zoom_before), "Zoom blocked while paused")
	paused = false
	print("Camera failures = ", failures)
	quit(failures)
