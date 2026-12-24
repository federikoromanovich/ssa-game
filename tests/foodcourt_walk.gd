extends SceneTree
## Run the same first-person scene as the standalone food court build.

const TABLES := [
	Vector2(-6.07, 0.15), Vector2(-6.07, 3.54), Vector2(5.9, -1.2),
	Vector2(5.9, 2.1), Vector2(5.9, 5.25), Vector2(-2.28, 5.16), Vector2(1.78, 5.16)
]
var failures := 0
var excluded: Array[RID] = []


func _initialize() -> void:
	run.call_deferred()


func check(ok: bool, label: String) -> void:
	if not ok:
		failures += 1
		printerr("FAIL ", label)


func expect_hit(origin: Vector3, expected: Vector3) -> void:
	var query := PhysicsRayQueryParameters3D.create(origin, expected + origin.direction_to(expected) * .2)
	query.exclude = excluded
	var hit := root.world_3d.direct_space_state.intersect_ray(query)
	check(not hit.is_empty() and expected.distance_to(hit.position) < .01,
			"Collision at %s from %s" % [expected, origin])


func check_dining_room(model: Node) -> void:
	var floorboards := model.get_node_or_null("Parquet") as MeshInstance3D
	var finish := floorboards.material_override as ShaderMaterial if floorboards else null
	check(finish != null, "Oak shader")
	if finish:
		for channel in ["parquet", "orm", "normal_tex"]:
			var texture := finish.get_shader_parameter(channel) as Texture2D
			check(texture != null and texture.get_size() == Vector2(4096, 4096), "4K " + channel)
	check(get_nodes_in_group("foodcourt_npcs").size() == 3, "Three NPCs")
	for role in ["Cashier", "Guest", "Visitor"]:
		var npc := model.get_node_or_null(role) as MeshInstance3D
		check(npc != null and npc.mesh != null and npc.visible and npc.is_in_group("foodcourt_npcs"),
				"Visible NPC " + role)
		var face := model.get_node_or_null(role + "Face") as MeshInstance3D
		check(face != null and face.mesh != null and face.is_visible_in_tree() and npc != null
				and face.global_position.distance_to(npc.global_position) < .35, "Head aligned " + role)
	for part in ["Sign", "KitchenRegister", "Terminal01", "Terminal02"]:
		var prop := model.get_node_or_null(part) as MeshInstance3D
		check(prop != null and prop.mesh != null and prop.visible, "Visible " + part)
	check(model.find_children("Table*", "MeshInstance3D", false, false).size() == TABLES.size(),
			"Seven dining tables")
	for i in TABLES.size():
		var center: Vector2 = TABLES[i]
		var tabletop := Vector3(center.x, .755, center.y)
		expect_hit(tabletop + Vector3.UP, tabletop)
		var rows := [-.36, .36] if i in [0, 3, 5, 6] else [0.0]
		for side in [-1, 1]:
			for row in rows:
				var chair := Vector3(center.x + side * .78, .842, center.y + row)
				expect_hit(chair + Vector3.UP, chair)


func check_obstacles(player: CharacterBody3D) -> void:
	# Approach both terminals from the side to avoid the guest using the second one.
	for x in [.1, 2.2]:
		expect_hit(Vector3(x - .95, 1.34, -1.52), Vector3(x - .38, 1.34, -1.52))
	for point in [Vector3(2.16, .02, -.851), Vector3(-4.44, .02, -1.62)]:
		var approach := Transform3D(Basis.IDENTITY, point + Vector3.BACK * 1.1)
		check(not player.test_move(approach, Vector3.FORWARD * .4), "Clear approach to %s" % point)
		check(player.test_move(approach, Vector3.FORWARD * 1.1), "Guest blocks player at %s" % point)
	for x in [-8.0, 8.0]:
		expect_hit(Vector3(0, 1.85, 2), Vector3(x, 1.85, 2))
	expect_hit(Vector3(0, 1.2, 4), Vector3(0, 1.2, 7))
	expect_hit(Vector3(-3.15, .55, 0), Vector3(-3.15, .55, -3.2))


func move_for(action: String, ticks: int) -> void:
	Input.action_press(action)
	for tick in ticks:
		await physics_frame
	Input.action_release(action)
	for tick in 12:
		await physics_frame


func run() -> void:
	var scene := load("res://locations/foodcourt/walk.tscn") as PackedScene
	if not scene:
		quit(1)
		return
	var walk := scene.instantiate()
	root.add_child(walk)
	for tick in 15:
		await physics_frame
	var player := walk.get_node_or_null("Player") as CharacterBody3D
	var model := walk.get_node_or_null("Restaurant/Model")
	if not player or not model:
		printerr("Missing restaurant or player")
		quit(1)
		return
	excluded.append(player.get_rid())
	check(player.is_on_floor(), "Player stands on the floor")
	var view := root.get_camera_3d()
	check(view != null and view.global_position.y > 1.4, "Active walk camera")
	check_dining_room(model)
	check_obstacles(player)
	var cashier := model.get_node_or_null("CashierFace") as MeshInstance3D
	check(walk.get_node("Restaurant").get("attention") < .05, "Cashier is idle at spawn")

	# Walk from the actual spawn all the way to the counter and along it to the till.
	await move_for("ui_up", 195)
	check(player.position.distance_to(Vector3(-1.68, 0, -2.91)) < .04, "Counter stops forward movement")
	check(cashier != null and cashier.rotation.y > .14, "Cashier looks toward approaching player")
	await move_for("ui_left", 36)
	check(player.position.distance_to(Vector3(-3.15, 0, -2.91)) < .06, "Reach cashier along counter")
	check(cashier != null and absf(cashier.rotation.y) < .08
			and walk.get_node("Restaurant").get("attention") > .9, "Cashier follows player to till")
	await move_for("ui_down", 40)
	check(player.is_on_floor() and player.position.z > -1.48, "Leave the till freely")
	print("Food court walk: ", failures, " failures")
	quit(failures)
