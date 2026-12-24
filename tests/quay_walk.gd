extends SceneTree

var failures := 0
var excluded: Array[RID] = []


func _initialize() -> void:
	run.call_deferred()


func check(ok: bool, label: String) -> void:
	if not ok:
		failures += 1
		printerr("FAIL ", label)


func expect_hit(origin: Vector3, expected: Vector3) -> void:
	var target := expected + origin.direction_to(expected) * 0.2
	var query := PhysicsRayQueryParameters3D.create(origin, target)
	query.exclude = excluded
	var hit := root.world_3d.direct_space_state.intersect_ray(query)
	check(not hit.is_empty() and expected.distance_to(hit.position) < 0.005,
			"Collision at %s from %s" % [expected, origin])


func cross_walkway(player: CharacterBody3D) -> void:
	player.rotation = Vector3.ZERO
	player.position = Vector3(0, 0.02, 24.65)
	Input.action_press("ui_up")
	for tick in 1280:
		await physics_frame
	Input.action_release("ui_up")
	check(player.is_on_floor() and absf(player.position.z + 24.71) < 0.03,
			"Walk to the opposite end and stop within capsule radius of the boundary")
	for action in ["ui_left", "ui_right"]:
		player.position = Vector3(0, 0.02, 5)
		player.velocity = Vector3.ZERO
		Input.action_press(action)
		for tick in 90:
			await physics_frame
		Input.action_release(action)
		var limit := -3.11 if action == "ui_left" else 3.11
		check(absf(player.position.x - limit) < 0.03, "Side barrier on " + action)


func check_benches(player: CharacterBody3D) -> void:
	var benches := get_nodes_in_group("quay_benches")
	check(benches.size() == 3, "Three benches")
	var places := [Vector3(2.76, 0.46, 14), Vector3(-2.76, 0.46, -1.25), Vector3(2.76, 0.46, -15)]
	for bench in benches:
		var seat := bench.get_node_or_null("Seat") as Marker3D
		var approach := bench.get_node_or_null("Approach") as Marker3D
		if not seat or not approach:
			check(false, "Missing seat or approach on " + bench.name)
			continue
		var point := seat.global_position
		places.erase(point)
		expect_hit(point + Vector3.UP, point)
		var forward := -seat.global_basis.z
		check(forward.x * signf(point.x) < -0.99, "Seat faces the walkway")
		var target := approach.global_position
		expect_hit(target + Vector3.UP, target)
		check(absf(target.y) < 0.01 and (target - point).dot(forward) > 0.65,
				"Approach on the deck in front of seat")
		var start := Transform3D(Basis.IDENTITY, Vector3(0, 0.02, target.z))
		check(not player.test_move(start, Vector3.RIGHT * target.x), "Approach is clear")
		check(player.test_move(start, Vector3.RIGHT * point.x), "Bench stops player")
	check(places.is_empty(), "Seats match the three wooden benches")


func run() -> void:
	var scene := load("res://locations/embankment/walk.tscn") as PackedScene
	if not scene:
		quit(1)
		return
	var walk := scene.instantiate()
	root.add_child(walk)
	for tick in 15:
		await physics_frame

	var player := walk.get_node_or_null("Player") as CharacterBody3D
	check(player != null and player.is_on_floor(), "Player stands on the deck")
	var camera := root.get_camera_3d()
	check(camera != null and camera.global_position.y > 1.4, "Active walk camera")
	if player:
		excluded.append(player.get_rid())
		check_benches(player)

	for z in [-24.95, 0.0, 24.95]:
		var origin := Vector3(0, 1.5, z)
		expect_hit(origin, Vector3(0, 0, z))
		for x in [-3.4, 3.4]:
			expect_hit(origin, Vector3(x, 1.5, z))
	for z in [-25, 25]:
		expect_hit(Vector3(0, 1, 0), Vector3(0, 1, z))

	if player:
		await cross_walkway(player)

	print("Quay walk: ", failures, " failures")
	quit(failures)
