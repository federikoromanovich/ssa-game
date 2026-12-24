extends MeshInstance3D
## Pick the diffusion profile at runtime so an import works in either renderer.

func _ready() -> void:
	if RenderingServer.get_current_rendering_method() != "forward_plus":
		return
	var source := get_active_material(0) as BaseMaterial3D
	if not source:
		return
	var skin := source.duplicate() as BaseMaterial3D
	skin.backlight_enabled = false
	skin.subsurf_scatter_enabled = true
	skin.subsurf_scatter_skin_mode = true
	skin.subsurf_scatter_strength = 0.19
	skin.subsurf_scatter_transmittance_enabled = true
	skin.subsurf_scatter_transmittance_depth = 0.006
	skin.subsurf_scatter_transmittance_color = Color(0.65, 0.26, 0.15, 0.3)
	set_surface_override_material(0, skin)
