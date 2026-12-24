extends SceneTree

var failures := 0


func check(ok: bool, label: String) -> void:
	if not ok:
		failures += 1
		printerr("FAIL ", label)


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var scene := load("res://locations/embankment/walk.tscn") as PackedScene
	if not scene:
		quit(1)
		return
	var walk := scene.instantiate()
	root.add_child(walk)
	for tick in 5:
		await process_frame
	var quay := walk.get_node("Quay")
	var model := quay.get_node("Model")
	var deck := model.get_node("Deck") as MeshInstance3D
	var area := deck.get_aabb()
	print("Deck ",area)
	check(is_equal_approx(area.size.x,6.8) and is_equal_approx(area.size.z,50.), "Deck geometry measures 6.8 x 50")
	check(area.get_center().length()<.0001 and area.size.y<.0001, "Origin")
	var wood := deck.mesh.surface_get_material(0) as BaseMaterial3D
	var finish := deck.get_active_material(0) as ShaderMaterial
	check(wood.vertex_color_use_as_albedo, "Baked contacts used in engine")
	var maps := {"larch":wood.albedo_texture,"grain":wood.roughness_texture,"fibers":wood.normal_texture}
	for key in maps:
		var texture := finish.get_shader_parameter(key) as Texture2D
		check(texture != null and texture == maps[key] and texture.get_size()==Vector2(4096,4096),
				"4K texture bound to " + key)
	for node in ["BridgeGallery","Skyline","ParkCanopy","WestLanding","StairsSouth","StairsNorth"]:
		check(model.has_node(node), "Model contains " + node)
	var meshes := model.find_children("Bench*", "MeshInstance3D", false, false)
	check(meshes.size() == 3, "Three seat meshes")
	for mesh in meshes:
		var box: AABB = mesh.get_aabb()
		var marker := quay.get_node("Bounds/"+str(mesh.name)+"/Seat") as Marker3D
		check(box.has_point(marker.global_position) and
				absf(marker.global_position.z-box.get_center().z)<.005 and
				absf(marker.global_position.x-box.get_center().x)<.036, "Seat in bench mesh")
	var water := model.get_node("River") as MeshInstance3D
	var mirror := quay.get_node("Mirror") as SubViewport
	var lens := mirror.get_camera_3d()
	var eye := root.get_camera_3d()
	check(lens != null and lens!=eye and lens.cull_mask & water.layers == 0, "No recursive rendering")
	check(water.material_override.get_shader_parameter("reflected") == mirror.get_texture(),
			"Planar reflection is bound")
	check(absf(lens.position.y+eye.position.y-2*water.get_aabb().get_center().y)<.01,
			"Camera mirrors over the surface")
	check(lens.fov == eye.fov and lens.global_basis.is_conformal(), "Mirror orientation")
	print("Quay import: ", failures, " failures")
	quit(failures)
