@tool
extends EditorScenePostImport

func _post_import(scene: Node) -> Object:
	for part in scene.find_children("*", "MeshInstance3D", true, false):
		if part.name == "Exterior":
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if str(part.name).ends_with("Face") or part.name in ["Sign","Cashier","Guest","Visitor","Exterior","Terminal01","Terminal02"]:
			part.lod_bias = 24.0
		if part.name in ["Cashier","Guest","Visitor"]:
			part.add_to_group("foodcourt_npcs",true)
		for i in part.mesh.get_surface_count():
			var m := part.mesh.surface_get_material(i) as StandardMaterial3D
			if not m:
				continue
			m.vertex_color_use_as_albedo = true
			m.vertex_color_is_srgb = false
			m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
			if m.resource_name.begins_with("Palm"):
				m.cull_mode = BaseMaterial3D.CULL_DISABLED
			if m.resource_name in ["Bulb","KitchenWarm","KitchenAmber"]:
				m.emission_energy_multiplier = 3.2
			elif m.resource_name in ["Neon","Scarlet","Backlit"]:
				m.emission_energy_multiplier = 1.65
			elif m.resource_name == "Exterior":
				m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				m.emission_enabled = false
			elif m.resource_name.begins_with("KitchenMenu") or m.resource_name in ["kiosk","order","poster","queue","summer","coffee"]:
				m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				m.emission_enabled = false
				m.vertex_color_use_as_albedo = false
	return scene
