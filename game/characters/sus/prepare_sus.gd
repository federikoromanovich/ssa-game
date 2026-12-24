@tool
extends EditorScenePostImport

const SkinProfile := preload("res://characters/skin_profile.gd")

# Linear vertex colours supply hair and iris pigment. The head uses a PBR atlas.
func _post_import(scene: Node) -> Object:
	for instance in scene.find_children("*", "MeshInstance3D", true, false):
		# Decimating a colour boundary turns the pupil into a diamond.
		# Retain corneal polar rings at conversation and portrait distances.
		if instance.name in [&"Eye_L", &"Eye_R"]:
			instance.lod_bias = 20.0
		var mesh: Mesh = instance.mesh
		for i in mesh.get_surface_count():
			var material := mesh.surface_get_material(i) as BaseMaterial3D
			if not material:
				continue
			if mesh.surface_get_format(i) & Mesh.ARRAY_FORMAT_COLOR:
				material.vertex_color_use_as_albedo = true
				material.vertex_color_is_srgb = false
			if material.albedo_texture:
				material.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
			# Limit the skin profile to articulated faces. Mobile cannot load a
			# serialized Forward+ transmission material, even before first draw.
			if instance.name == &"Head" and i == 0 and instance.find_blend_shape_by_name(&"JawOpen") >= 0:
				material.backlight_enabled = true
				material.backlight = Color(0.12, 0.047, 0.023)
				if not instance.get_script():
					instance.set_script(SkinProfile)
	return scene
