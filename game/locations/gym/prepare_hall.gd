@tool
extends EditorScenePostImport
## Walls are drawn from indoors only. The sky card must never cast a shadow.
func _post_import(scene: Node) -> Object:
	scene.get_node("Campus").cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	scene.get_node("Masonry").cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	for instance in scene.find_children("*", "MeshInstance3D", true, false):
		var mesh: Mesh = instance.mesh
		for i in mesh.get_surface_count():
			var material := mesh.surface_get_material(i) as BaseMaterial3D
			if material:
				material.vertex_color_use_as_albedo = true
				material.vertex_color_is_srgb = false
				material.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return scene
