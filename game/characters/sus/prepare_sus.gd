@tool
extends EditorScenePostImport

# COLOR_0 contains linear contact shadows. The skin texture supplies the hue.
func _post_import(scene: Node) -> Object:
	for instance in scene.find_children("*", "MeshInstance3D", true, false):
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
	return scene
