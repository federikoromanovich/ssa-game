extends SceneTree

var failures := 0


func check(ok: bool, label: String) -> void:
	if not ok:
		failures += 1
		printerr("FAIL ", label)


func check_floor(floor_mesh: MeshInstance3D) -> void:
	check(floor_mesh != null and floor_mesh.mesh != null, "Floor exists")
	if failures:
		return
	var bounds := floor_mesh.get_aabb()
	check(is_equal_approx(bounds.size.x, 8.0) and is_equal_approx(bounds.size.z, 10.0),
			"Eight by ten metres")
	var material := floor_mesh.mesh.surface_get_material(0) as BaseMaterial3D
	check(material != null and material.vertex_color_use_as_albedo, "Baked contacts used in engine")
	var finish := floor_mesh.get_active_material(0) as ShaderMaterial
	check(finish != null and finish.shader != null, "In-game varnish shader")
	if failures:
		return
	for key in ["parquet", "orm"]:
		var texture := finish.get_shader_parameter(key) as Texture2D
		var source := material.albedo_texture if key == "parquet" else material.roughness_texture
		check(texture != null and texture == source and texture.get_size() == Vector2(4096,4096),
				"4K texture bound to " + key)


func _initialize():
	var scene := load("res://locations/gym/hall.tscn") as PackedScene
	if scene == null:
		quit(1)
		return
	var hall := scene.instantiate()
	check_floor(hall.get_node_or_null("Model/Parquet"))
	var shell := hall.get_node_or_null("Model/Masonry") as MeshInstance3D
	var sky := hall.get_node_or_null("Model/Campus") as MeshInstance3D
	check(shell != null and shell.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED,
			"Sun is blocked at single-sided walls and roof")
	check(sky != null and sky.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF,
			"Backdrop does not eclipse the windows")
	check(sky != null and sky.lod_bias >= 100, "Keep the panorama seams at oblique angles")
	print("Gym import: ", failures, " failures")
	hall.free()
	quit(failures)
