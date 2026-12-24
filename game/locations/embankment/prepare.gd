@tool
extends EditorScenePostImport

func _post_import(scene: Node) -> Object:
	for part in scene.find_children("*", "MeshInstance3D", true, false):
		if part.name in ["Skyline", "River", "Foundation", "Deck"]:
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			part.lod_bias = 96.0
		if part.name in ["River", "Foundation"]:
			part.layers = 2
		elif part.name in ["Ground","Autumn","Railing","Guides","ParkCanopy","ParkBorder"]:
			part.layers = 4
		elif part.name == "BridgeGallery":
			part.layers = 8
		elif str(part.name).begins_with("Stairs"):
			part.layers = 16
		for i in part.mesh.get_surface_count():
			var mat := part.mesh.surface_get_material(i) as StandardMaterial3D
			if not mat:
				continue
			mat.vertex_color_use_as_albedo = true
			mat.vertex_color_is_srgb = false
			mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
			if mat.emission_enabled:
				match mat.resource_name:
					"Core":
						mat.emission_energy_multiplier = 9.0
					"Glass":
						mat.emission_energy_multiplier = 4.1
					"BridgeLamp", "BridgeEdge":
						mat.emission_energy_multiplier = 3.9
					_:
						mat.emission_energy_multiplier = 2.5
	return scene
