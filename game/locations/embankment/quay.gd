extends Node3D
## Left bank of the river. All dimensions in local coordinates, in metres.
@onready var mirror: SubViewport = $Mirror
@onready var camera: Camera3D = $Mirror/Camera3D
@onready var surface: ShaderMaterial = $Model/River.material_override


var haze := QuadMesh.new()


func _ready() -> void:
	haze.size = Vector2(1.76,1.76)
	var amber := ShaderMaterial.new()
	amber.shader = preload("res://locations/embankment/halo.gdshader")
	haze.material = amber
	for z in range(-25,26,5):
		lamp(Vector3(-3.49,1.05,z), 3.8, 3.9)
		lamp(Vector3(3.21,.43,z), .42, 1.45)
	for z in range(-20,21,10):
		lamp(Vector3(3.78,3.32,z), 7.0, 7.0, 5)
	for side in [-1,1]:
		for row in [0,1,2,3]:
			for x in [-3.345,3.345]:
				lamp(Vector3(x,1.235+(.62 if row==3 else 0.),side*(25.72+4.56*row)), 1.94, 3.74, 16)
	for x in [-49,-5,6]:
		lamp(Vector3(x,4.52,-28.76), 11.0, 5.7, 8)
	surface.set_shader_parameter("reflected",mirror.get_texture())
	# The lighting camera never sees the river or the submerged foundation.
	camera.environment = $Night.environment.duplicate()
	camera.environment.glow_enabled = false
	process_priority = 20


func lamp(point: Vector3, energy: float, reach: float, mask: int = 1) -> void:
	var glow := OmniLight3D.new()
	glow.position = point
	glow.light_cull_mask = mask
	glow.light_color = Color(1.0, .59, .25)
	glow.light_energy = energy
	glow.omni_range = reach
	glow.light_size = .118
	glow.omni_attenuation = 1.36
	add_child(glow)
	if energy > 1.0 and absf(point.z) <= 25.0:
		var halo := MeshInstance3D.new()
		halo.mesh = haze
		halo.position = point
		halo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		halo.extra_cull_margin = 1.5
		add_child(halo)


func _process(_delta: float) -> void:
	var view := get_viewport().get_camera_3d()
	if not view:
		return
	var screen := get_viewport().get_visible_rect().size
	if screen.y > 0.0:
		var width := roundi(mirror.size.y * screen.x / screen.y)
		if width > 0 and mirror.size.x != width:
			mirror.size.x = width
	camera.fov = view.fov
	camera.keep_aspect = view.keep_aspect
	var pose := global_transform.affine_inverse() * view.get_camera_transform()
	pose.origin.y = -1.7 - pose.origin.y
	pose.basis.x.y *= -1.0
	pose.basis.z.y *= -1.0
	pose.basis.y = pose.basis.z.cross(pose.basis.x)
	camera.global_transform = global_transform * pose
