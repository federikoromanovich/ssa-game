extends SceneTree

const TOLERANCE := 0.002 # metres, includes mesh compression at import
var failures := 0


func check(ok: bool, label: String) -> void:
	if not ok:
		failures += 1
		printerr("FAIL ", label)


func measure(actor: Node3D, expected: float, require_ink: bool) -> float:
	check(actor.global_basis.is_equal_approx(Basis.IDENTITY), actor.name + " original scale and orientation")
	var bottom := INF
	var top := -INF
	var found_ink := false
	var found_skin := false
	for part: MeshInstance3D in actor.find_children("*", "MeshInstance3D", true, false):
		if not part.is_visible_in_tree() or not part.mesh:
			continue
		var bounds := part.global_transform * part.get_aabb()
		bottom = minf(bottom, bounds.position.y)
		top = maxf(top, bounds.end.y)
		for i in part.mesh.get_surface_count():
			var material := part.get_active_material(i) as BaseMaterial3D
			if require_ink and material and material.resource_name == "Face":
				found_skin = true
				check(part.name == "Head" and part.mesh.get_surface_count() == 1, "Shared ear and face material")
				check(material.vertex_color_use_as_albedo, "Baked shadows")
				check(material.albedo_texture != null and material.albedo_texture.get_size() == Vector2(4096, 4096), "Face atlas")
				check(material.normal_texture != null and material.normal_texture.get_size() == Vector2(4096, 4096), "Face normals")
				check(material.roughness_texture != null, "Skin roughness")
			if require_ink and material and material.resource_name == "Tattoo":
				found_ink = true
				check(material.albedo_texture != null, "Tattoo texture")
				check((part.mesh.surface_get_format(i) & Mesh.ARRAY_FORMAT_TEX_UV) != 0, "Tattoo UVs")
				# The character faces +Z, so his right is local -X.
				var vertices: PackedVector3Array = part.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
				var local := actor.global_transform.affine_inverse() * part.global_transform
				var ink_end := -INF
				for v in vertices:
					ink_end = maxf(ink_end, (local * v).x)
				check(not vertices.is_empty() and ink_end < 0, "Tattoo on right arm")
	if require_ink:
		check(found_ink, "Tattoo material")
		check(found_skin, "Face material")
	check(absf(bottom) < TOLERANCE, actor.name + " soles on floor")
	var height := top - bottom
	check(absf(height - expected) < TOLERANCE, "%s height %.4f m" % [actor.name, height])
	return height


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var scene := load("res://characters/slavon/compare.tscn") as PackedScene
	if not scene:
		quit(1)
		return
	var stage := scene.instantiate()
	root.add_child(stage)
	var floor_mesh := stage.get_node_or_null("Floor") as MeshInstance3D
	check(floor_mesh != null and floor_mesh.mesh != null, "Ground plane")
	if floor_mesh and floor_mesh.mesh:
		var floor_bounds := floor_mesh.global_transform * floor_mesh.get_aabb()
		check(absf(floor_bounds.end.y) < TOLERANCE, "Floor at zero")
	var slavon := stage.get_node_or_null("Slavon") as Node3D
	var sus := stage.get_node_or_null("Sus") as Node3D
	check(slavon != null and sus != null, "Both models in comparison scene")
	if slavon and sus:
		check(is_equal_approx(slavon.global_position.z, sus.global_position.z), "Same depth at camera")
		var short_height := measure(slavon, 1.50, true)
		var tall_height := measure(sus, 1.84, false)
		var difference := tall_height - short_height
		check(absf(difference - 0.34) < TOLERANCE, "Height difference 34 cm")
		print("Slavon %.4f m, Sus %.4f m, difference %.1f cm" % [short_height, tall_height, difference * 100])
	stage.free()
	print("Slavon comparison, failures = ", failures)
	quit(failures)
