extends SceneTree

const TOLERANCE := 0.002 # Allow 2 mm for mesh compression.
var failures := 0


func check(ok: bool, label: String) -> void:
	if not ok:
		failures += 1
		printerr("FAIL ", label)


func measure(actor: Node3D, expected: float) -> void:
	var bottom := INF
	var top := -INF
	var textures := {}
	var skin_found := false
	for part: MeshInstance3D in actor.find_children("*", "MeshInstance3D", true, false):
		if not part.is_visible_in_tree() or not part.mesh:
			continue
		var bounds := part.global_transform * part.get_aabb()
		bottom = minf(bottom, bounds.position.y)
		top = maxf(top, bounds.end.y)
		for i in part.mesh.get_surface_count():
			var material := part.get_active_material(i) as BaseMaterial3D
			check(material != null, "%s surface %d material" % [part.name, i])
			if material and material.albedo_texture:
				if part.name == "Head":
					skin_found = true
					check(material.vertex_color_use_as_albedo, actor.name + " contact shading")
					check(material.albedo_texture.get_size() == Vector2(2048, 2048), "Skin atlas")
					check(material.normal_texture != null and material.roughness_texture != null, "Skin PBR")
				check(material.albedo_texture.get_width() > 0, "Readable texture")
				check(part.mesh.surface_get_format(i) & Mesh.ARRAY_FORMAT_TEX_UV != 0, "Texture UVs")
				textures[material.albedo_texture] = true
	check(skin_found and textures.size() >= 2, actor.name + " skin and clothing textures")
	check(absf(bottom) < TOLERANCE, actor.name + " soles on floor")
	check(absf(top - bottom - expected) < TOLERANCE, actor.name + " height")
	print("%s %.4f m, %d albedo textures" % [actor.name, top - bottom, textures.size()])


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var scene := load("res://characters/npc/showcase.tscn") as PackedScene
	if not scene:
		quit(1)
		return
	var stage := scene.instantiate()
	root.add_child(stage)
	var soldier := stage.get_node_or_null("Soldier") as Node3D
	var civilian := stage.get_node_or_null("Civilian") as Node3D
	check(soldier != null and civilian != null, "Both NPCs in studio")
	if soldier and civilian:
		check(soldier.global_position.x < civilian.global_position.x, "Soldier on left")
		measure(soldier, 1.80)
		measure(civilian, 1.74)
	stage.free()
	print("NPC import failures = ", failures)
	quit(failures)
