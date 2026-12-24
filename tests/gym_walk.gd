extends SceneTree

var failures := 0


func _initialize() -> void:
	run.call_deferred()


func check(ok: bool, label: String) -> void:
	if not ok:
		failures += 1
		printerr("FAIL ", label)


func key(code: Key, down: bool) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.keycode = code
	event.pressed = down
	Input.parse_input_event(event)
	Input.flush_buffered_events()


func walk_for(code: Key, ticks: int) -> void:
	key(code, true)
	for tick in ticks:
		await physics_frame
	key(code, false)


func mouse_motion(delta: Vector2, drag: bool) -> void:
	var event := InputEventMouseMotion.new()
	event.relative = delta
	event.screen_relative = delta
	if drag:
		event.button_mask = MOUSE_BUTTON_MASK_LEFT
	root.push_input(event, true)


func run() -> void:
	var scene := load("res://locations/gym/walk.tscn") as PackedScene
	if not scene:
		quit(1)
		return
	var walk := scene.instantiate()
	root.add_child(walk)
	for tick in 15:
		await physics_frame
	var view := root.get_camera_3d()
	if not view:
		printerr("No active camera")
		quit(1)
		return
	var start := view.global_position
	check(start.distance_to(Vector3(-2.72, 1.655, 4.24)) < 0.01, "Standing at eye height")
	check(-view.global_basis.z.dot(start.direction_to(Vector3(0.02, 1.36, -2.62))) > 0.999,
			"Initial view down court")
	await walk_for(KEY_W, 40)
	var offset := view.global_position - start
	check(offset.length() > 0.8 and -offset.normalized().dot(view.global_basis.z) > 0.99,
			"W follows the direction of view")

	var player := walk.get_node_or_null("Player") as CharacterBody3D
	if not player:
		printerr("Missing player")
		quit(1)
		return
	player.rotation = Vector3.ZERO
	for code in [KEY_A, KEY_D]:
		player.position = Vector3(0, 0.02, 0)
		await walk_for(code, 150)
		var distance := player.position.x * (-1 if code == KEY_A else 1)
		check(distance > 2.6 and distance < 3.3, "Bench stops sideways movement")
	for code in [KEY_W, KEY_S]:
		player.position = Vector3(-1.6, 0.02, 0)
		await walk_for(code, 180)
		var distance := player.position.z * (-1 if code == KEY_W else 1)
		check(distance > 4.0 and distance < 4.8, "End wall stops player")

	for obstacle in [Vector3(0,0.02,-3.5), Vector3(3.42,0.02,-1.7), Vector3(2.4,0.02,2.1)]:
		player.position = obstacle
		player.velocity = Vector3.ZERO
		await walk_for(KEY_S if obstacle.z > 0 else KEY_W, 90)
		var limit := 3.75 if obstacle.z > 0 else (4.55 if obstacle.x == 0 else 2.92)
		check(abs(player.position.z) < limit and abs(player.position.z) > abs(obstacle.z)+0.4,
				"Blocked by the wall bars, loose ball or mats")

	var facing := view.global_basis
	mouse_motion(Vector2(300, -200), false)
	check(view.global_basis.is_equal_approx(facing), "Free cursor leaves camera still")
	mouse_motion(Vector2(300, -200), true)
	check(-view.global_basis.z.x > 0.3 and -view.global_basis.z.y > 0.25, "Look right and up")
	mouse_motion(Vector2(-600, 900), true)
	check(view.global_basis.z.x > 0 and view.global_basis.z.y > 0.85 and view.global_basis.y.y > 0,
			"Look left and down without flipping")

	var stopped := view.global_transform
	key(KEY_ESCAPE, true)
	key(KEY_ESCAPE, false)
	mouse_motion(Vector2(400, -500), true)
	await walk_for(KEY_W, 40)
	check(paused and view.global_transform.is_equal_approx(stopped), "Esc pauses walking and look")
	key(KEY_ESCAPE, true)
	key(KEY_ESCAPE, false)
	await create_timer(0.35).timeout
	mouse_motion(Vector2(200, -500), true)
	await walk_for(KEY_W, 40)
	check(not paused and view.global_basis.z.dot(stopped.basis.z) < 0.7
			and view.global_position.z < stopped.origin.z - 0.8, "Walking and look resume after Esc")
	print("Gym walk: ", failures, " failures")
	quit(failures)
