extends SceneTree
## Inspect the imported meshes and drive them through the same API as the player.

const Face = preload("res://characters/sus/expression.gd")
const ACTORS := ["sus/sus_army", "sus/sus_civil", "slavon/slavon", "npc/soldier", "npc/civilian"]
const CHANNELS := [&"Blink_L", &"Blink_R", &"JawOpen", &"Smile", &"BrowUp"]

var failures := 0


func check(ok: bool, label: String) -> void:
	if not ok:
		printerr("FAIL ", label)
		failures += 1


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	for key in ACTORS:
		var scene := load("res://characters/%s.glb" % key) as PackedScene
		check(scene != null, key + " imported")
		if not scene:
			continue
		var actor := scene.instantiate()
		root.add_child(actor)
		var head := actor.find_child("Head", true, false) as MeshInstance3D
		check(head != null, key + " head")
		if head:
			check_skin(head, key)
			check_morphs(head, key)
			check_motion(actor, head, key)
		actor.free()
	var args := OS.get_cmdline_user_args()
	if not args.is_empty() and failures == 0:
		await capture_game(args[0])
		await capture_cast(args[0])
	print("Facial sculpt failures = ", failures)
	quit(failures)


func check_skin(head: MeshInstance3D, key: String) -> void:
	var skin := head.get_active_material(0) as BaseMaterial3D
	check(skin != null and skin.normal_texture != null and skin.roughness_texture != null,
		key + " PBR detail")
	if skin and RenderingServer.get_current_rendering_method() == "forward_plus":
		check(skin.subsurf_scatter_enabled and skin.subsurf_scatter_skin_mode
			and skin.subsurf_scatter_strength > 0.0, key + " native skin diffusion")
	elif skin:
		check(skin.backlight_enabled and skin.backlight.r > 0.0, key + " mobile backlight")


func check_morphs(head: MeshInstance3D, key: String) -> void:
	var mesh := head.mesh as ArrayMesh
	var neutral: PackedVector3Array = mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var targets := mesh.surface_get_blend_shape_arrays(0)
	for channel in CHANNELS:
		var i := head.find_blend_shape_by_name(channel)
		check(i >= 0 and i < targets.size(), "%s %s" % [key, channel])
		if i < 0 or i >= targets.size():
			continue
		var vertices: PackedVector3Array = targets[i][Mesh.ARRAY_VERTEX]
		var movement := 0.0
		for v in vertices.size():
			var delta := vertices[v]
			if mesh.blend_shape_mode == Mesh.BLEND_SHAPE_MODE_NORMALIZED:
				delta -= neutral[v]
			movement = maxf(movement, delta.length_squared())
		check(vertices.size() == neutral.size() and sqrt(movement) > 0.0005,
			"%s %s moves actual vertices" % [key, channel])


func check_motion(actor: Node, head: MeshInstance3D, key: String) -> void:
	var face := Face.new()
	face.setup(head)
	var rest := {}
	var parts := ["Eye_L", "Eye_R", "Brows", "Lashes", "Hair", "Mouth"]
	if key.begins_with("sus/"):
		parts.append("Frames")
	for label in parts:
		var part := actor.find_child(label, true, false) as MeshInstance3D
		check(part != null, key + " " + label)
		if part:
			rest[part] = head.global_transform.affine_inverse() * part.global_transform
	var left := actor.find_child("Eye_L", true, false) as Node3D
	var right := actor.find_child("Eye_R", true, false) as Node3D
	if left and right:
		check((left as MeshInstance3D).lod_bias >= 10.0 and (right as MeshInstance3D).lod_bias >= 10.0,
			key + " corneal detail")
		var distance := left.global_position.distance_to(right.global_position)
		check(distance > 0.04 and distance < 0.085, key + " distinct eye pivots")
	head.transform = Transform3D(Basis(Vector3.UP, 0.28), Vector3(0.1, -0.3, 0.1))
	var blink := 0.0
	var jaw := 0.0
	var smile := 0.0
	for tick in 150:
		face.update(1.0 / 60.0, 1.0, 0.6)
		blink = maxf(blink, weight(head, &"Blink_L"))
		jaw = maxf(jaw, weight(head, &"JawOpen"))
		smile = maxf(smile, weight(head, &"Smile"))
	check(blink > 0.98 and weight(head, &"Blink_R") < 0.01, key + " blink and reopen")
	check(jaw > 0.2 and smile > 0.4, key + " jaw and smile")
	face.pose(1.0, 0.0, 0.35, 0.5, 0.6, Vector2(6.0, 2.0))
	check(weight(head, &"Blink_L") == 1.0 and weight(head, &"Blink_R") == 0.0,
		key + " independent lids")
	for part: MeshInstance3D in rest:
		var relative := head.global_transform.affine_inverse() * part.global_transform
		var bind: Transform3D = rest[part]
		var name := String(part.name)
		check(relative.origin.distance_to(bind.origin) < 0.0001, key + " neck binding " + name)
		if name.begins_with("Eye_"):
			check(part.get_aabb().size.z > 0.015, key + " eyeball depth " + name)
			check(not relative.basis.is_equal_approx(bind.basis), key + " gaze rotation " + name)
		else:
			check(relative.basis.is_equal_approx(bind.basis), key + " neck rotation " + name)
		for channel in CHANNELS:
			if part.find_blend_shape_by_name(channel) >= 0:
				check(is_equal_approx(weight(part, channel), weight(head, channel)),
					"%s %s follows %s" % [key, name, channel])


func weight(part: MeshInstance3D, channel: StringName) -> float:
	var i := part.find_blend_shape_by_name(channel)
	return part.get_blend_shape_value(i) if i >= 0 else 0.0


## Optional live captures. Run with a graphics device, --fixed-fps 60
## --disable-render-loop and pass an output directory after --.
func capture_game(folder: String) -> void:
	if DisplayServer.get_name() == "headless" or DirAccess.make_dir_recursive_absolute(folder) != OK:
		check(false, "Capture needs an absolute output directory and graphics display")
		return
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_MINIMIZED)
	var world := (load("res://play/third_person.tscn") as PackedScene).instantiate()
	root.add_child(world)
	for tick in 16:
		await process_frame
	save_frame(folder, "game")
	for down in [true, false]:
		var event := InputEventKey.new()
		event.keycode = KEY_F
		event.physical_keycode = KEY_F
		event.pressed = down
		Input.parse_input_event(event)
		Input.flush_buffered_events()
	for tick in 58:
		await process_frame
	save_frame(folder, "portrait")
	var player := world.get_node("Player")
	player.set_physics_process(false)
	player.get_node("Orbit").set_physics_process(false)
	root.get_camera_3d().fov = 27.0
	var face: Face = player.get("face")
	capture_poses(face, folder, "")
	# Clay keeps the animated scene's vertices, lights and camera. Opaque gray
	# lenses would hide both lids, so remove only the glasses for inspection.
	var clay := StandardMaterial3D.new()
	clay.albedo_color = Color(0.66, 0.66, 0.66)
	clay.roughness = 0.72
	clay.cull_mode = BaseMaterial3D.CULL_DISABLED
	for part: MeshInstance3D in player.get_node("Sus").find_children("*", "MeshInstance3D", true, false):
		part.material_override = clay
		if part.name == &"Frames":
			part.hide()
	capture_poses(face, folder, "clay_")
	world.free()


func capture_poses(face: Face, folder: String, prefix: String) -> void:
	face.pose(0.0, 0.0, 0.0, 0.0, 0.0, Vector2.ZERO)
	save_frame(folder, prefix + "neutral")
	face.pose(1.0, 1.0, 0.0, 0.0, 0.0, Vector2.ZERO)
	save_frame(folder, prefix + "blink")
	face.pose(0.0, 0.0, 0.50, 0.75, 0.35, Vector2(6.0, 1.0))
	save_frame(folder, prefix + "smile")


func save_frame(folder: String, label: String) -> void:
	RenderingServer.force_draw(false, 1.0 / 60.0)
	RenderingServer.force_draw(false, 1.0 / 60.0)
	var image := root.get_texture().get_image()
	var path := folder.path_join(label + ".png")
	check(image and image.save_png(path) == OK, "Save " + path)


## Use the same lighting and lens for the other actors, and a shared
## ground plane for comparing heights. The authored scenes remain unchanged.
func capture_cast(folder: String) -> void:
	root.msaa_2d = Viewport.MSAA_DISABLED
	var stage := (load("res://characters/slavon/compare.tscn") as PackedScene).instantiate()
	root.add_child(stage)
	stage.get_node("Slavon").free()
	stage.get_node("Sus").free()
	var camera := stage.get_node("Camera3D") as Camera3D
	var actors: Array[Node3D] = []
	for i in ACTORS.size():
		var model := (load("res://characters/%s.glb" % ACTORS[i]) as PackedScene).instantiate() as Node3D
		stage.add_child(model)
		model.position.x = (i - 2) * 0.675
		actors.append(model)
	camera.size = 2.12
	await process_frame
	save_frame(folder, "cast")
	camera.rotation = Vector3.ZERO
	for i in actors.size():
		var actor := actors[i]
		var eye := actor.find_child("Eye_L", true, false) as Node3D
		camera.size = 0.316 if i == 2 else 0.378
		camera.position = Vector3(actor.position.x, eye.global_position.y - 0.028, 3.0)
		actor.rotation.y = -0.36 if i % 2 == 0 else 0.36
		await process_frame
		await process_frame
		save_frame(folder, ACTORS[i].get_file())
	stage.free()
