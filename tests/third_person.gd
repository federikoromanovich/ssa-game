extends SceneTree

var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, label: String) -> void:
	if not ok:
		printerr("FAIL ", label)
		failures += 1

func key(code: Key, down: bool) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.keycode = code
	event.pressed = down
	Input.parse_input_event(event)
	Input.flush_buffered_events()

func wait_frames(n: int) -> void:
	for i in n:
		await physics_frame

func run() -> void:
	var scene := load("res://play/third_person.tscn") as PackedScene
	if not scene:
		quit(1)
		return
	var world := scene.instantiate()
	root.add_child(world)
	await wait_frames(18)
	var player := world.get_node("Player") as CharacterBody3D
	var view := root.get_camera_3d()
	var start := player.position
	check(view.global_position.distance_to(start) > 2.1, "Camera behind character")
	key(KEY_W, true)
	await wait_frames(60)
	var rig := player.get_node("Sus/sus_army/Body/SusRig") as Skeleton3D
	check(rig.get_bone_pose(rig.find_bone("foot_l")).origin.length() > .02, "Rig follows walking pose")
	var walk := start.z - player.position.z
	check(walk > 1.1 and walk < 1.85, "Walk")
	key(KEY_SHIFT, true)
	await wait_frames(60)
	var run_distance := start.z - player.position.z - walk
	check(run_distance > 3.45 and run_distance < 4.65, "Run with Shift")
	key(KEY_SHIFT, false)
	await wait_frames(30)
	check(absf(player.velocity.length() - 1.55) < 0.1, "Return to walk")
	key(KEY_W, false)
	await wait_frames(30)
	check(player.velocity.length() < 0.05, "Stop")
	key(KEY_F,true)
	key(KEY_F,false)
	await wait_frames(60)
	check(view.global_position.distance_to(player.position+Vector3.UP*1.71)<.85,"F close-up")
	key(KEY_F,true)
	key(KEY_F,false)
	await wait_frames(55)
	check(view.global_position.distance_to(player.position)>2.1,"F return")
	check(get_nodes_in_group("quay_benches").size()==3,"Three quay seats")
	for bench in get_nodes_in_group("quay_benches"):
		player.global_position = bench.get_node("Approach").global_position
		await wait_frames(5)
		key(KEY_E,true)
		key(KEY_E,false)
		await wait_frames(160)
		var head := player.get_node("Sus/sus_army/Head") as MeshInstance3D
		var chin := head.to_global(Vector3(0,1.58,.04))
		var seat: Vector3 = bench.get_node("Seat").global_position
		check(chin.y < 1.275 and chin.y > 1.08 and Vector2(chin.x-seat.x,chin.z-seat.z).length() < .29,"Sit on " + str(bench.name))
		key(KEY_E,true)
		key(KEY_E,false)
		await wait_frames(85)
		check(head.to_global(Vector3(0,1.58,.04)).y > 1.5, "Stand up")
	# Trigger E at the approach point while sprinting along the bench.
	player.position = Vector3(2.12,.01,15.95)
	key(KEY_W,true)
	key(KEY_SHIFT,true)
	await wait_frames(40)
	key(KEY_E,true)
	key(KEY_E,false)
	key(KEY_SHIFT,false)
	key(KEY_W,false)
	await wait_frames(192)
	check(absf(player.position.z-14.)<.08 and player.get_node("Sus/sus_army/Head").to_global(Vector3.UP*1.58).y<1.3, "Stop before sitting from sprint")
	key(KEY_2,true)
	key(KEY_2,false)
	await wait_frames(8)
	player.position = Vector3(-2.31,.005,-3.23)
	await wait_frames(4)
	check(world.hints.caption=="Открыть дверь","Look at locker when near the bench")
	var doors := [Vector3(-2.2,.01,-3.78),Vector3(2.2,.01,-3.78),Vector3(0,.01,3.78)]
	for i in doors.size():
		var door := world.get_node_or_null("Hall/Hinge%d"%(i+1)) as Node3D
		if not door:
			check(false, "Missing interactive gym door")
			continue
		var closed := door.global_transform
		player.position = doors[i]
		await wait_frames(5)
		for opening in [true,false]:
			key(KEY_E,true)
			key(KEY_E,false)
			var contacts := 0
			var miss := 0.
			for tick in 212:
				await physics_frame
				var angle := closed.basis.get_rotation_quaternion().angle_to(door.global_basis.get_rotation_quaternion())
				if angle>.08 and angle<1.32:
					var handle := door.to_global(Vector3(-.699,1.04,.067))
					var hand := rig.to_global(rig.get_bone_pose(rig.find_bone("hand_r"))*Vector3(-.232,.792,.072))
					miss = maxf(miss,hand.distance_to(handle))
					contacts += 1
			print("Hinge ",i+1," open ",opening," contact frames ",contacts," max error ",miss)
			check(contacts>25 and miss<.027, "Hand remains on handle")
			var goal := closed.basis*Basis(Vector3.UP,1.4 if opening else 0.)
			check(door.global_basis.is_equal_approx(goal), "Door motion " + str(opening))
	for spot in [Vector3(-2.78,0,-.49),Vector3(-2.78,0,3.12),Vector3(-2.78,0,-3.12),Vector3(2.78,0,0),Vector3(2.78,0,2.98)]:
		player.position=spot
		player.get_node("Sus").rotation.y = signf(spot.x)*PI*.5
		await wait_frames(5)
		check(world.hints.caption=="Сесть","Gym bench prompt at " + str(spot))
		key(KEY_E,true)
		key(KEY_E,false)
		await wait_frames(162)
		check(world.hints.caption=="Встать","Gym bench " + str(spot))
		key(KEY_E,true)
		key(KEY_E,false)
		await wait_frames(85)
	key(KEY_3,true)
	key(KEY_3,false)
	await wait_frames(20)
	check(world.has_node("Restaurant"),"Foodcourt loaded")
	key(KEY_W,true)
	await wait_frames(58)
	key(KEY_W,false)
	check(player.position.z < 1.4, "Walk in foodcourt")
	key(KEY_1,true)
	key(KEY_1,false)
	await wait_frames(8)
	check(get_nodes_in_group("quay_benches").size()==3,"Return to quay")
	print("Third person failures = ", failures)
	quit(failures)
